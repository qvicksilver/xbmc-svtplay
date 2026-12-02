from __future__ import absolute_import
import inspect
import os
import sys
import unittest
from unittest import mock
# Manipulate path first to add stubs
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/lib")

from resources.lib.api import svt

class FakeResponse:
  def __init__(self, text="", json_data=None, status_code=200):
    self.text = text
    self._json_data = json_data
    self.status_code = status_code

  def json(self):
    return self._json_data

def fake_get(responses):
  def _get(url, **_kwargs):
    return responses[url]
  return _get

class TestSvtModule(unittest.TestCase):

  def assertHasContent(self, list):
    if list == None:
      self.fail("List is None")
      return False
    return True

  def assertHasContentStrict(self, list):
    if list == None:
      self.fail("List is None")
    if len(list) < 1:
      self.fail("List is empty")

  def test_get_alphas(self):
    alphas = svt.getAlphas()
    self.assertHasContentStrict(alphas)

  def test_get_video_json(self):
    json_obj = svt.getVideoJSON("ch-svt2")
    self.assertHasContent(json_obj)
  
  def test_get_svt_video_json(self):
    """
    This test is using an actual video ID.
    https://www.svtplay.se/video/22789702/babblarna/sov-gott-babblarna-sasong-5-avsnitt-9
    Might break in Match 4th 2021... 
    """
    svt_id = "ew17zDY"
    video_json = svt.getSvtVideoJson(svt_id)
    self.assertIsNotNone(video_json)
    self.assertTrue(video_json["videoReferences"])

  def test_episode_url_to_show_url(self):
    url = "/video/22132986/some-thing-here/abel-och-fant-sasong-2-kupa-pa-rymmen"
    actual = svt.episodeUrlToShowUrl(url)
    expected = "some-thing-here"
    self.assertEqual(actual, expected)

  def test_episode_url_to_show_url_2(self):
    url = "/bluey"
    actual = svt.episodeUrlToShowUrl(url)
    expected = "bluey"
    self.assertEqual(actual, expected)

  def test_single_video_url_to_show_url(self):
    url = "/video/22132986/some-thing-here"
    actual = svt.episodeUrlToShowUrl(url)
    self.assertIsNone(actual)

  def test_resolve_show_json_with_null_resolve_url(self):
    json_obj = {
      "videoReferences": [
        {
          "format": "hls",
          "resolve": None,
          "url": "https://example.com/stream.m3u8?foo=bar"
        }
      ]
    }
    actual = svt.resolveShowJson(json_obj)
    self.assertEqual(actual["videoUrl"], "https://example.com/stream.m3u8?foo=bar")

  def test_resolve_show_json_skips_encrypted_dash(self):
    json_obj = {
      "videoReferences": [
        {
          "format": "dash-hbbtv-avc",
          "resolve": "https://example.com/resolve-dash",
          "url": "https://example.com/ignored.mpd"
        },
        {
          "format": "hls",
          "resolve": None,
          "url": "https://example.com/stream.m3u8"
        }
      ]
    }
    encrypted = (
      '<MPD><Period><AdaptationSet><ContentProtection '
      'schemeIdUri="urn:uuid:e2719d58-a985-b3c9-781a-b030af78d30e"/>'
      '</AdaptationSet></Period></MPD>'
    )
    responses = {
      "https://example.com/resolve-dash": FakeResponse(
        json_data={"location": "https://example.com/encrypted.mpd"}),
      "https://example.com/encrypted.mpd": FakeResponse(text=encrypted),
    }
    with mock.patch.object(svt._SESSION, "get", side_effect=fake_get(responses)):
      actual = svt.resolveShowJson(json_obj)
    self.assertEqual(actual["videoUrl"], "https://example.com/stream.m3u8")

  def test_resolve_show_json_uses_unencrypted_dash(self):
    json_obj = {
      "videoReferences": [
        {
          "format": "dash-hbbtv-avc",
          "resolve": "https://example.com/resolve-dash",
          "url": "https://example.com/ignored.mpd"
        },
        {
          "format": "hls",
          "resolve": None,
          "url": "https://example.com/stream.m3u8"
        }
      ]
    }
    responses = {
      "https://example.com/resolve-dash": FakeResponse(
        json_data={"location": "https://example.com/clear.mpd"}),
      "https://example.com/clear.mpd": FakeResponse(text="<MPD><Period/></MPD>"),
    }
    with mock.patch.object(svt._SESSION, "get", side_effect=fake_get(responses)):
      actual = svt.resolveShowJson(json_obj)
    self.assertEqual(actual["videoUrl"], "https://example.com/clear.mpd")

  def test_resolve_show_json_returns_drm_when_only_option(self):
    json_obj = {
      "videoReferences": [
        {
          "format": "dash-hbbtv-avc",
          "resolve": "https://example.com/resolve-dash",
          "url": "https://example.com/ignored.mpd"
        }
      ]
    }
    encrypted = '<MPD><Period><ContentProtection/></Period></MPD>'
    responses = {
      "https://example.com/resolve-dash": FakeResponse(
        json_data={"location": "https://example.com/encrypted.mpd"}),
      "https://example.com/encrypted.mpd": FakeResponse(text=encrypted),
    }
    with mock.patch.object(svt._SESSION, "get", side_effect=fake_get(responses)):
      actual = svt.resolveShowJson(json_obj)
    self.assertEqual(actual["videoUrl"], "https://example.com/encrypted.mpd")

if __name__ == "__main__":
  unittest.main()
