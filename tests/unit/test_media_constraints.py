import base64
import unittest

from pydantic import ValidationError

from app.posts.api.schemas import PostCreate
from app.shared.domain.media_constraints import MAX_IMAGE_BYTES
from app.sites.api.schemas import SiteTemplateCreate


def image_data_url(size: int) -> str:
    return "data:image/png;base64," + base64.b64encode(b"x" * size).decode("ascii")


class PostMediaTests(unittest.TestCase):
    def make_post(self, content: str, blocks=None) -> PostCreate:
        return PostCreate(
            title="Prueba",
            excerpt="Resumen",
            content=content,
            blocks=blocks or [],
        )

    def test_accepts_image_at_two_megabytes(self):
        self.make_post(f"[imagen]: {image_data_url(MAX_IMAGE_BYTES)}")

    def test_rejects_image_over_two_megabytes(self):
        with self.assertRaises(ValidationError):
            self.make_post(f"[imagen]: {image_data_url(MAX_IMAGE_BYTES + 1)}")

    def test_rejects_video_files_but_accepts_youtube_links(self):
        with self.assertRaises(ValidationError):
            self.make_post("[video]: https://example.com/clip.mp4")
        self.make_post("[video]: https://www.youtube.com/watch?v=dQw4w9WgXcQ")

    def test_validates_media_blocks_as_well_as_content(self):
        with self.assertRaises(ValidationError):
            self.make_post("Texto", [{"type": "video", "url": "data:video/mp4;base64,AAAA"}])


class SiteMediaTests(unittest.TestCase):
    def make_site(self, media_type: str, media_url: str) -> SiteTemplateCreate:
        return SiteTemplateCreate(name="Prueba", media_type=media_type, media_url=media_url)

    def test_accepts_image_at_two_megabytes(self):
        self.make_site("image", image_data_url(MAX_IMAGE_BYTES))

    def test_rejects_image_over_two_megabytes(self):
        with self.assertRaises(ValidationError):
            self.make_site("image", image_data_url(MAX_IMAGE_BYTES + 1))

    def test_video_must_be_a_youtube_link(self):
        with self.assertRaises(ValidationError):
            self.make_site("video", "https://example.com/clip.mp4")
        self.make_site("video", "https://youtu.be/dQw4w9WgXcQ")

    def test_still_limits_embedded_image_when_media_is_disabled(self):
        with self.assertRaises(ValidationError):
            self.make_site("none", image_data_url(MAX_IMAGE_BYTES + 1))


if __name__ == "__main__":
    unittest.main()
