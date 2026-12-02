from __future__ import absolute_import,unicode_literals
import time
import xbmc # pylint: disable=import-error
import xbmcgui # pylint: disable=import-error
import xbmcplugin # pylint: disable=import-error

from resources.lib import helper

class Playback:

    def __init__(self, plugin_handle):
        self.plugin_handle = plugin_handle
    
    def play_video(self, video_url, subtitle_url, show_subtitles, is_live=False):
        player = xbmc.Player()
        start_time = time.time()
        is_hls = video_url.split("?")[0].endswith("m3u8")
        mime_type = "application/vnd.apple.mpegurl" if is_hls else "application/dash+xml"
        list_item = xbmcgui.ListItem(path=video_url)
        list_item.setMimeType(mime_type)
        # inputstream.adaptive is required for DASH and is kept for live HLS.
        # For on-demand HLS it misdetects SVT's master playlists as live and
        # starts at the live edge (immediate EOF), so use native playback there.
        if not is_hls or is_live:
            manifest_type = "hls" if is_hls else "mpd"
            list_item.setProperty('inputstream', 'inputstream.adaptive')
            list_item.setProperty('inputstream.adaptive.manifest_type', manifest_type)
        list_item.setContentLookup(False)
        xbmcplugin.setResolvedUrl(self.plugin_handle, True, list_item)
        if subtitle_url:
            while not player.isPlaying() and time.time() - start_time < 10:
                time.sleep(1.)
                player.setSubtitles(subtitle_url)
            if not show_subtitles:
                player.showSubtitles(False)    