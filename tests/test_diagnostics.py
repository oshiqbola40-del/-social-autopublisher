import tempfile
import unittest
from pathlib import Path

from app.config import Config
from app.diagnostics import run_diagnostics


class FakeBot:
    async def get_me(self):
        return type("Identity", (), {"username": "demo_bot", "id": 123})()


class DiagnosticsTests(unittest.IsolatedAsyncioTestCase):
    async def test_report_lists_missing_platform_configuration(self):
        with tempfile.TemporaryDirectory() as output_dir:
            config = Config(
                telegram_bot_token="configured-token",
                telegram_allowed_user_id=42,
                openai_api_key="",
                openai_model="gpt-4o-mini",
                youtube_client_secrets_file=f"{output_dir}/missing-client.json",
                instagram_access_token="",
                instagram_business_account_id="",
                instagram_video_base_url="",
                youtube_token_file=f"{output_dir}/missing-token.json",
                auto_post_enabled=False,
                auto_post_interval_hours=6,
                output_dir=Path(output_dir) / "output",
            )

            report = await run_diagnostics(config, FakeBot())

        self.assertIn("Telegram: ulandi (@demo_bot)", report)
        self.assertIn("OpenAI: kalit yo'q", report)
        self.assertIn("YouTube: Google OAuth client fayli yo'q", report)
        self.assertIn("Instagram: access token yoki professional account ID yetishmaydi", report)
        self.assertIn("Avtomatik jadval: o'chirilgan", report)
        self.assertNotIn("configured-token", report)


if __name__ == "__main__":
    unittest.main()
