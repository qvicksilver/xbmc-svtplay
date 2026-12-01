from __future__ import absolute_import,unicode_literals
import xbmc # pylint: disable=import-error

def log(msg, loglevel=xbmc.LOGDEBUG):
    log_str = "[plugin.video.svtplay] {}".format(msg)
    xbmc.log(log_str, loglevel)

def error(msg):
    log(msg, xbmc.LOGERROR)
