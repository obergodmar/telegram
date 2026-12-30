import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("export_android", ROOT / "scripts/export-android.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def contrast(fg, bg):
    def luminance(rgb):
        values = [int(rgb[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(
            w * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
            for w, v in zip((0.2126, 0.7152, 0.0722), values)
        )

    a, b = sorted((luminance(fg), luminance(bg)))
    return (b + 0.05) / (a + 0.05)


def composite(color, background):
    """Theme sources store alpha last (RGBA), before Android export."""
    alpha = int(color[7:9], 16) / 255 if len(color) == 9 else 1
    return "#" + "".join(
        f"{round(int(color[i : i + 2], 16) * alpha + int(background[i : i + 2], 16) * (1 - alpha)):02x}"
        for i in (1, 3, 5)
    )


class AndroidTests(unittest.TestCase):
    def test_overlay_and_secondary_text_contrast(self):
        # UndoView uses these colors for quiz explanations, undo notices and links.
        # Test translucent surfaces over both extremes of a photo wallpaper.
        pairs = [
            ("undo_infoColor", "undo_background"),
            ("undo_cancelColor", "undo_background"),
            ("chat_secretTimerText", "chat_secretTimerBackground"),
            ("chat_gifSaveHintText", "chat_gifSaveHintBackground"),
            ("player_actionBarTitle", "player_actionBar"),
            ("player_actionBarSubtitle", "player_actionBar"),
            ("player_time", "player_background"),
            ("chats_date", "windowBackgroundWhite"),
            ("chats_date", "chats_pinnedOverlay"),
            ("chat_messagePanelHint", "chat_messagePanelBackground"),
            ("chat_recordVoiceCancel", "chat_messagePanelBackground"),
            ("profile_status", "windowBackgroundWhite"),
            ("emptyListPlaceholder", "windowBackgroundWhite"),
            ("windowBackgroundWhiteHintText", "windowBackgroundWhite"),
            ("chat_attachMediaBanText", "chat_attachMediaBanBackground"),
            ("passport_authorizeText", "passport_authorizeBackground"),
            ("passport_authorizeText", "passport_authorizeBackgroundSelected"),
            ("picker_badgeText", "picker_badge"),
            ("returnToCallText", "returnToCallBackground"),
            ("chat_serviceText", "chat_serviceBackground"),
            ("chat_serviceLink", "chat_serviceBackground"),
            ("chat_unreadMessagesStartText", "chat_unreadMessagesStartBackground"),
            ("dialogTextLink", "dialogBackground"),
            ("windowBackgroundWhiteLinkText", "windowBackgroundWhite"),
            ("windowBackgroundWhiteGreenText", "windowBackgroundWhite"),
            ("windowBackgroundWhiteGreenText2", "windowBackgroundWhite"),
            ("chat_replyPanelName", "chat_messagePanelBackground"),
            ("chat_botSwitchToInlineText", "chat_inBubble"),
            ("location_sendLiveLocationText", "windowBackgroundWhite"),
        ]
        for direction in ("in", "out"):
            for suffix in ("ContactNameText", "FileNameText", "ReplyNameText", "SiteNameText", "PsaNameText"):
                pairs.append((f"chat_{direction}{suffix}", f"chat_{direction}Bubble"))
                pairs.append((f"chat_{direction}{suffix}", f"chat_{direction}BubbleSelected"))
            for state in ("", "Selected"):
                pairs.append((f"chat_messageLink{direction.title()}", f"chat_{direction}Bubble{state}"))
        for source in sorted((ROOT / "src").glob("*/android")):
            colors = dict(line.split(": ", 1) for line in source.read_text().splitlines() if line.strip())
            for fg, bg in pairs:
                for wallpaper in ("#000000", "#ffffff"):
                    with self.subTest(flavor=source.parent.name, fg=fg, bg=bg, wallpaper=wallpaper):
                        self.assertGreaterEqual(contrast(colors[fg], composite(colors[bg], wallpaper)), 4.5)

    def test_embedded_wallpaper_preserves_bytes_and_overrides_color(self):
        source = "chat_wallpaper: #000000\nchat_wallpaper_gradient_to1: #ffffff\nchat_inBubble: #313244\n"
        wallpaper = b"\xff\xd8\xff\x00\n=image bytes\xff\xd9"
        result = MODULE.export_file(source, wallpaper)
        colors, embedded = result.split(b"WPS\n", 1)
        self.assertNotIn(b"chat_wallpaper", colors)
        self.assertIn(b"chat_inBubble=", colors)
        self.assertEqual(embedded, wallpaper + b"\nWPE\n")
        self.assertEqual(MODULE.export_file(source), MODULE.export(source).encode())

    def test_native_signed_argb(self):
        self.assertEqual(
            MODULE.export(
                "name: Example\ndark: true\nwhite: #ffffff\nblack: #000000\n"
                "scrim: #00000066\nclear: #00000000\nred: #ff000080\n"
            ),
            "white=-1\nblack=-16777216\nscrim=1711276032\nclear=0\nred=-2130771968\n",
        )

    def test_invalid_color_and_duplicate_rejected(self):
        for source in ("dialogTextBlue: #2F81e66f5CC9", "a: #ffffff\na: #000000"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                MODULE.export(source)

    def test_readability_and_exports(self):
        pairs = [
            ("chat_messagePanelVoiceDuration", "chat_messagePanelVoiceBackground"),
            ("actionBarDefaultSearchPlaceholder", "actionBarDefault"),
            ("actionBarDefaultSearchArchivedPlaceholder", "actionBarDefaultArchived"),
            ("dialogSearchText", "dialogSearchBackground"),
            ("dialogSearchHint", "dialogSearchBackground"),
            ("sharedMedia_linkPlaceholderText", "sharedMedia_linkPlaceholder"),
            ("chat_messageTextIn", "chat_inBubble"),
            ("chat_messageTextOut", "chat_outBubble"),
            ("chat_inTimeText", "chat_inBubble"),
            ("chat_outTimeText", "chat_outBubble"),
        ]
        for source in sorted((ROOT / "src").glob("*/android")):
            with self.subTest(flavor=source.parent.name):
                colors = dict(line.split(": ", 1) for line in source.read_text().splitlines() if line.strip())
                exported = MODULE.export(source.read_text()).splitlines()
                self.assertEqual(len(exported), len(colors) - 3)
                for fg, bg in pairs:
                    self.assertGreaterEqual(contrast(colors[fg], colors[bg]), 4.5, (fg, bg))
                for key in ("chat_gifSaveHintText", "chat_mediaTimeText", "chat_mediaInfoText"):
                    self.assertEqual(colors[key], "#ffffff")


if __name__ == "__main__":
    unittest.main()
