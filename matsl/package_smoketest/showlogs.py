#!/usr/bin/env python
# $Id$

# Generate The XEmacs Package Smoketest Report

import sys
import os
import re
import time

from xemacsBinBuilds import urls

# Output
IP = None

# Find log status in file.
def logstatus(log):
    p = os.popen("tail -n 1 " + log)
    m = re.match(p.readline()[:-1], 'Status = 0')
    p.close()
    return m != None

# Get status info for all builds on a row
def getRowInfo(dir, logname):
    result = []
    
    m = re.match('(.*)_(.*)_(.*)\.log\.tail', logname)
    if not m:
        return result
    
    date = m.group(1)
    buildtype = m.group(2)
    buildarch = m.group(3)

    # There are only three builds ... but we show 4 as a reminder
    for bnum, buildarch in ((1, "21.4-mule"), (2, "21.5-mule"), (3, "21.4-nomule"), (4, "21.5-nomule")):
 	log = date +  "_" +  buildtype + "_" + buildarch + ".log"
        logpath = os.path.join(dir, log)
 	macros = date + "_macro_err_" + buildarch + ".txt"

        if not os.path.exists(logpath):
            result += [(False, None, None, buildarch)]
        else:
            result += [(logstatus(logpath), log, macros, buildarch)]

    return (date, result)

# Generate each build row ...
def log2html(row):
    if len(row) == 0:
        return
    
    date, info = row
    print >> IP, '<tr align="center">'
    print >> IP, '<td align="center">' + date + '</td>'

    for (status, log, macros, buildarch) in info:
        if log == None:
            print >> IP, '<td class="buildfail" align="center">No build</td>'
            continue
        td = ''
        if status:
            td = '<td class="buildok">ok<br>'
        else:
            td = '<td class="buildfail">FAIL<br>'
        print >> IP, td + '<a href="' + log + '">Full</a> | <a href="' + log + '.tail">Tail</a> | <a href="' + macros + '">Macros</a></td>'
    print >> IP, '</tr>'

# Generate RSS
def generateRSS(rows, RSS):

    print >> RSS, """<?xml version="1.0"?>
<rss version="2.0">
  <channel>
    <title>The XEmacs Package Smoketest</title>
    <link>http://labb.contactor.se/~matsl/smoketest/logs/</link>
    <description>The XEmacs Package Smoketest</description>"""

    for date, rowinfo in rows:
        for (status, log, macros, buildarch) in rowinfo:
            if log == None:
                continue
            print >> RSS, "    <item>"
            print >> RSS, "      <title>" + date + ' ' + buildarch,
            if status:
                print >> RSS, "Success",
            else:
                print >> RSS, "FAILURE",
            print >> RSS, """</title>
      <link>http://labb.contactor.se/~matsl/smoketest/logs/</link>
    </item>"""
    print >> RSS, """  </channel>
</rss>
"""

# Get first build
logfiles = []
for l in os.listdir('build/logs'):
    if re.match("^.*21.4-mule\.log\.tail$", l):
        logfiles.append(l)
logfiles.sort()
logfiles.reverse()

# Generate pages ...
print >> IP, """<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01//EN"
  "http://www.w3.org/TR/html4/strict.dtd">

<html>
  <head>
    <link rel="STYLESHEET" type="text/css" href="style.css">
    <meta http-equiv="Content-Type" content="text/html; charset=ISO-8859-1">
    <meta name="author" content="Mats Lidell">
    <title>XEmacs Packages Smoketest</title>
    <link rel="alternate" type="application/rss+xml" 
          href="feed.rss" title="RSS feed for My Page">
  </head>
  <body>
    <p>
      <a href="http://www.xemacs.org"> <img src="xemacs-smoke.jpg" alt="XEmacs -- Fire and smoke"></a>
    </p>
    <h1>XEmacs Package Smoketest</h1>

    <!-- Produced by:  \$Id$ -->
"""
    
print >> IP, '<table border=2 width=\"100%\"><tr><th>Builds</th>' + \
      '<th><a href="' + urls['21.4-mule'] + '">21.4 mule</a></th>' + \
      '<th><a href="' + urls['21.5-mule'] + '">21.5 mule</a></th>' + \
      '<th><a href="' + urls['21.4-nomule'] + '">21.4 NO mule</a></th>' + \
      '<th><a href="' + urls['21.5-nomule'] + '">21.5 NO mule</a></th>' + \
      '\n'

## Disabled builds
## "<th><a href=" + urls['21.1-mule'] + ">21.1 mule</a></th>" + \
## "<th><a href=" + urls['21.1-nomule'] + ">21.1 NO mule</a></th>\n" + \

# Generate table one row at a time ...
rows=[]
for l in logfiles:
    rows.append(getRowInfo("build/logs", l))
for r in rows:
    log2html(r)
    
print >> IP, """</table>
<p><a href="build-logs">Build history</a></p>
"""

# Add on news ...
for l in open("news").readlines():
    print >> IP, l,

print >> IP, "<p>Updated: " + time.asctime() + "</p>"
print >> IP, "</body>\n</html>"

generateRSS(rows[:2], open('build/logs/feed.rss', 'w'))
