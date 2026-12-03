import os
import uuid
from datetime import date

import httpx
import pytest

BASE_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# Minimal valid WebP RIFF header + VP8 chunk
VALID_WEBP = b"RIFF\x1a\x00\x00\x00WEBPVP8 \x0e\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"


@pytest.mark.asyncio
async def test_lifelog_e2e_flow() -> None:
    suffix = uuid.uuid4().hex[:8]
    user_a_email = f"alice_{suffix}@example.com"
    user_b_email = f"bob_{suffix}@example.com"
    password = "StrongPassword123!"

    async with httpx.AsyncClient(base_url=BASE_URL, timeout=15.0) as client:
        # 1. Health & OpenAPI
        health_resp = await client.get("/health")
        assert health_resp.status_code == 200
        assert health_resp.json() == {"status": "ok"}

        openapi_resp = await client.get("/openapi.json")
        assert openapi_resp.status_code == 200
        assert openapi_resp.json()["info"]["title"] == "LifeLog Archive API"

        # 2. Unauthenticated rejection
        me_unauth = await client.get("/api/v1/auth/me")
        assert me_unauth.status_code == 401

        # 3. Register User A & User B, Login, /auth/me
        reg_a = await client.post(
            "/api/v1/auth/register",
            json={"email": user_a_email, "password": password, "display_name": "Alice"},
        )
        assert reg_a.status_code == 201
        token_a = reg_a.json()["access_token"]
        user_a_id = reg_a.json()["user"]["id"]

        login_a = await client.post(
            "/api/v1/auth/login",
            json={"email": user_a_email, "password": password},
        )
        assert login_a.status_code == 200
        token_a = login_a.json()["access_token"]

        me_a = await client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {token_a}"}
        )
        assert me_a.status_code == 200
        assert me_a.json()["id"] == user_a_id

        reg_b = await client.post(
            "/api/v1/auth/register",
            json={"email": user_b_email, "password": password, "display_name": "Bob"},
        )
        assert reg_b.status_code == 201
        token_b = reg_b.json()["access_token"]

        headers_a = {"Authorization": f"Bearer {token_a}"}
        headers_b = {"Authorization": f"Bearer {token_b}"}

        # 4. Create PRIVATE post (default date) & PUBLIC post (past date) with Korean #tag
        priv_resp = await client.post(
            "/api/v1/posts",
            headers=headers_a,
            json={
                "title": "비공개 일기",
                "content": "오늘 조용히 산책했다 #산책 #일상",
            },
        )
        assert priv_resp.status_code == 201
        priv_post = priv_resp.json()
        assert priv_post["visibility"] == "PRIVATE"
        assert priv_post["entry_date"] == date.today().isoformat()
        assert priv_post["user_id"] == user_a_id
        assert {t["name"] for t in priv_post["tags"]} == {"산책", "일상"}

        pub_resp = await client.post(
            "/api/v1/posts",
            headers=headers_a,
            json={
                "entry_date": "2025-08-15",
                "title": "가족 여행",
                "content": "작년에 가족들과 게 잡으러 갔다 #가족여행 #바다",
                "visibility": "PUBLIC",
            },
        )
        assert pub_resp.status_code == 201
        pub_post = pub_resp.json()
        assert pub_post["visibility"] == "PUBLIC"
        assert pub_post["entry_date"] == "2025-08-15"
        assert {t["name"] for t in pub_post["tags"]} == {"가족여행", "바다"}

        # 5. Entry dates dot indicator endpoint
        dates_resp = await client.get("/api/v1/posts/dates", headers=headers_a)
        assert dates_resp.status_code == 200
        assert date.today().isoformat() in dates_resp.json()["dates"]
        assert "2025-08-15" in dates_resp.json()["dates"]

        # 6. Multi-tenancy isolation: User B cannot read/update/delete User A's posts
        assert (
            await client.get(f"/api/v1/posts/{priv_post['id']}", headers=headers_b)
        ).status_code == 404
        assert (
            await client.patch(
                f"/api/v1/posts/{priv_post['id']}",
                headers=headers_b,
                json={"title": "hacked"},
            )
        ).status_code == 404
        assert (
            await client.delete(f"/api/v1/posts/{priv_post['id']}", headers=headers_b)
        ).status_code == 404

        # 7. Visibility control on public endpoints
        public_list = await client.get("/api/v1/public/posts", params={"tag": "가족여행"})
        assert public_list.status_code == 200
        public_ids = {item["id"] for item in public_list.json()["items"]}
        assert pub_post["id"] in public_ids
        assert priv_post["id"] not in public_ids

        assert (await client.get(f"/api/v1/public/posts/{pub_post['id']}")).status_code == 200
        assert (await client.get(f"/api/v1/public/posts/{priv_post['id']}")).status_code == 404

        # 8. Image upload & access control & size/MIME validation
        priv_img_up = await client.post(
            f"/api/v1/posts/{priv_post['id']}/images",
            headers=headers_a,
            files={"file": ("photo.webp", VALID_WEBP, "image/webp")},
        )
        assert priv_img_up.status_code == 201
        priv_img_id = priv_img_up.json()["id"]

        # Private image: 404 anonymous, 404 User B, 200 User A
        assert (await client.get(f"/api/v1/images/{priv_img_id}")).status_code == 404
        assert (
            await client.get(f"/api/v1/images/{priv_img_id}", headers=headers_b)
        ).status_code == 404
        owner_img = await client.get(f"/api/v1/images/{priv_img_id}", headers=headers_a)
        assert owner_img.status_code == 200
        assert owner_img.content == VALID_WEBP

        # Public image: 200 anonymous
        pub_img_up = await client.post(
            f"/api/v1/posts/{pub_post['id']}/images",
            headers=headers_a,
            files={"file": ("public.webp", VALID_WEBP, "image/webp")},
        )
        assert pub_img_up.status_code == 201
        pub_img_id = pub_img_up.json()["id"]
        anon_pub_img = await client.get(f"/api/v1/images/{pub_img_id}")
        assert anon_pub_img.status_code == 200
        assert anon_pub_img.content == VALID_WEBP

        # > 2MB upload rejected with 413
        oversized = VALID_WEBP + (b"\x00" * (2 * 1024 * 1024 + 100))
        too_large_resp = await client.post(
            f"/api/v1/posts/{priv_post['id']}/images",
            headers=headers_a,
            files={"file": ("huge.webp", oversized, "image/webp")},
        )
        assert too_large_resp.status_code == 413

        # Invalid MIME / spoofed magic bytes rejected with 415
        bad_mime_resp = await client.post(
            f"/api/v1/posts/{priv_post['id']}/images",
            headers=headers_a,
            files={"file": ("note.txt", b"hello world", "text/plain")},
        )
        assert bad_mime_resp.status_code == 415

        spoofed_resp = await client.post(
            f"/api/v1/posts/{priv_post['id']}/images",
            headers=headers_a,
            files={"file": ("fake.webp", b"not-a-webp-file", "image/webp")},
        )
        assert spoofed_resp.status_code == 415

        # 9. Update & Delete cleanup
        patch_resp = await client.patch(
            f"/api/v1/posts/{priv_post['id']}",
            headers=headers_a,
            json={"title": "수정된 일기", "content": "내용 수정 #수정태그"},
        )
        assert patch_resp.status_code == 200
        assert patch_resp.json()["title"] == "수정된 일기"
        assert {t["name"] for t in patch_resp.json()["tags"]} == {"수정태그"}

        assert (
            await client.delete(
                f"/api/v1/posts/{priv_post['id']}/images/{priv_img_id}",
                headers=headers_a,
            )
        ).status_code == 204
        assert (
            await client.delete(f"/api/v1/posts/{priv_post['id']}", headers=headers_a)
        ).status_code == 204
        assert (
            await client.delete(f"/api/v1/posts/{pub_post['id']}", headers=headers_a)
        ).status_code == 204

