from __future__ import absolute_import
import inspect
import os
import sys
import unittest
# Manipulate path first to add stubs
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/lib")

from resources.lib.api import graphql

class TestGraphQLModule(unittest.TestCase):

    def assertItems(self, items):
        self.assertIsNotNone(items)
        self.assertTrue(items)

    def test_getPopular(self):
        sut = graphql.GraphQL()
        items = sut.getPopular()
        self.assertItems(items)

    def test_getLatest(self):
        sut = graphql.GraphQL()
        items = sut.getLatest()
        self.assertItems(items)

    def test_getLastChance(self):
        sut = graphql.GraphQL()
        items = sut.getLastChance()
        self.assertItems(items)

    def test_getLive(self):
        sut = graphql.GraphQL()
        items = sut.getLive()
        self.assertItems(items)

    def test_getAtoO(self):
        sut = graphql.GraphQL()
        items = sut.getAtoO()
        self.assertItems(items)

    def test_getProgramsByLetter(self):
        sut = graphql.GraphQL()
        items = sut.getProgramsByLetter("A")
        self.assertItems(items)

    def test_getGenres(self):
        sut = graphql.GraphQL()
        items = sut.getGenres()
        self.assertItems(items)
    
    def test_getProgramsForGenre(self):
        sut = graphql.GraphQL()
        items = sut.getProgramsForGenre("nyheter")
        self.assertItems(items)
    
    def test_get_episodes_for_path(self):
        slug = "agenda"
        sut = graphql.GraphQL()
        items = sut.getEpisodesForPath(slug)
        self.assertItems(items)
  
    def test_search_results(self):
        search_term = "agenda"
        sut = graphql.GraphQL()
        items = sut.getSearchResults(search_term)
        self.assertItems(items)
        if len(items) < 1:
            # the hard coded search term needs
            # to be changed if it doesn't yield
            # any results => raise error to alert
            self.fail("search returned no results")

    def test_get_video_data_for_video_url(self):
        """
        This test is using an actual video url.
        """
        video_url = "/video/36902895/agenda/agenda-6-nov-21-15-1"
        expected_id = "KZL454V"
        sut = graphql.GraphQL()
        video_data = sut.getVideoDataForVideoUrl(video_url)
        self.assertEqual(video_data["svtId"], expected_id)
        self.assertEqual(video_data["blockedForChildren"], False)

    def test_get_thumbnail_url(self):
        image_id = "1234"
        image_changed = 5678
        expected_url = "https://www.svtstatic.se/image/medium/800/1234/5678"
        sut = graphql.GraphQL()
        actual_url = sut.get_thumbnail_url(image_id, image_changed)
        self.assertEqual(expected_url, actual_url)

    def test_getChannels(self):
        sut = graphql.GraphQL()
        channels = sut.getChannels()
        self.assertItems(channels)

    def test_convert_teaser_keeps_numeric_info_as_numbers(self):
        teaser = {
            "__typename": "Teaser",
            "heading": "A heading",
            "description": "<em>A description</em>",
            "images": {"wide": {"id": "1234", "changed": 5678}},
            "item": {
                "__typename": "Episode",
                "name": "An episode",
                "urls": {"svtplay": "/video/12345/an-episode"},
                "restrictions": {"onlyAvailableInSweden": False},
                "duration": 2675,
                "number": 3,
                "parent": {"name": "<b>A show</b>"},
                "images": {"cleanWide": {"id": "1234", "changed": 5678}}
            }
        }
        sut = graphql.GraphQL()
        play_item = sut._GraphQL__convert_teaser_to_play_item(teaser)
        self.assertEqual(play_item.info["plot"], "A description")
        self.assertEqual(play_item.info["tvshowtitle"], "A show")
        self.assertEqual(play_item.info["duration"], 2675)
        self.assertIsInstance(play_item.info["duration"], int)
        self.assertEqual(play_item.info["episode"], 3)
        self.assertIsInstance(play_item.info["episode"], int)
        self.assertEqual(play_item.title, "An episode - A show")
