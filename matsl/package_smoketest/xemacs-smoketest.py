#!/usr/bin/env python  
# -*- coding: iso-8859-1 -*-

## packages-smoketest.sh -- Script for smoketesting XEmacs package builds.

## $Id$

## This file is part of XEmacs

## XEmacs is free software; you can redistribute it and/or modify
## it under the terms of the GNU General Public License as published by
## the Free Software Foundation; either version 2 of the License, or
## (at your option) any later version.

## XEmacs is distributed in the hope that it will be useful,
## but WITHOUT ANY WARRANTY; without even the implied warranty of
## MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
## GNU General Public License for more details.

## You should have received a copy of the GNU General Public License
## along with this program; if not, write to the Free Software
## Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307 USA

import sys, os
from time import gmtime, strftime

WORKROOT=os.getcwd()
DATE = strftime("%Y-%m-%d-%H:%M", gmtime())

# Directories
BUILD_DIR=os.path.expandvars('$HOME/work/smoketest/build')
LOG_DIR=os.path.join(BUILD_DIR, 'logs')

# Programs
MAKE='make'

# Need some X-programs in PATH
os.environ['PATH'] += ':/usr/bin/X11'

# The XEmacs executables with which the smoketests are run.
BINARIES = { 
	'21.4-mule' : { 'mule' : 1, 'bin' : 'bin/xemacs-21.4.19' },
	'21.4-nomule' : { 'mule' : 0, 'bin' : 'nomule/bin/xemacs-21.4.19' },
	'21.5-mule' : { 'mule' : 1, 'bin' : 'bin/xemacs-21.5-b27' },

# disabled
#	'21.5-nomule' : { 'mule' : 0, 'bin' : 'nomule/bin/xemacs-21.5-b27' },

    }
		
TOPLEVEL_TARGETS = 'autoloads all install'
# TOPLEVEL_TARGETS = 'autoloads'

class log:
    def __init__(self, name):
        self.n = name
    def run(self, cmd):
        return os.system(cmd + ' >> ' + self.n + ' 2>&1')
    def append(self, str):
        f = open(self.n, 'a')
        print >> f, str
        f.close()
    def name(self):
        return self.n
        
def printProgramVersions(log, xemacs):
    log.run(xemacs + ' -vanilla -version')
    log.run('uname -a')
    log.run('makeinfo --version | head -1')
    log.run('tex --version | head -1')
    log.run('dvips --version | head -1')
    log.run('msgfmt --version | head -1')

def build(program, targets):
    xemacs=os.path.join(WORKROOT, BINARIES[program]['bin'])
    mule=BINARIES[program]['mule']

    # return 0                            # While debugging other stuff ..

    # BUILD_WITHOUT_MULE flag
    if mule:
        buildWithoutMule = ''
    else:
        buildWithoutMule = 't'

    ## This flag isn't used in the builds yet!?
    is21_5 = 'NO'    
##     # XEMACS_21_5 flag
##     if 1:
##         is21_5 = 'YES'
##     else:
##         is21_5 = 'NO'

    l = log('%s/%s_buildAll_%s.log' % (LOG_DIR, DATE, program))
    runString = '%s XEMACS_BINARY=%s XEMACS_21_5=%s BUILD_WITHOUT_MULE=%s ' % (MAKE, xemacs, is21_5, buildWithoutMule)
#    runString = '%s XEMACS_BINARY=%s XEMACS_21_5=%s BUILD_WITHOUT_MULE=%s ' % ('echo', xemacs, is21_5, buildWithoutMule) 

    # Cleaning up before running
    print '    Cleaning up ...'
    os.system(runString + 'extraclean >/dev/null 2>&1');

    # Main log
    l.append('------ Packages build smoketest -- all from top level')
    printProgramVersions(l, xemacs)
    l.append('------ make ' + targets)
    # l.append('------ About to execute: ' + runString)
    result = l.run(runString + targets)
    l.append('------ End of build -- all from top level')
    l.append('Status = ' + str(result))

    # Tail log
    os.system('tail -256 ' + l.name()  + ' > ' + l.name() + '.tail')

    # Check macros log
    os.system('find . -type f -name \*.el | xargs awk -f gen-macro-list.awk > macro.list')
    os.system('awk -f find-macro-err.awk < ' + l.name() + ' > ' + os.path.join(LOG_DIR, DATE + '_macro_err_' + program + '.txt'))

    if result == 0:
        print 'Looks good'
    else:
        print 'Problems. See', l.name(), 'for details'
        
    # Save sumo-package
    # os.system('cd ..; tar -zcf logs/xemacs-sumo-${DATE}-$N.tgz xemacs-packages mule-packages')
    
    # Remove installed packages
    os.system('rm -rf ../xemacs-packages ../mule-packages')

    return result

def mail(subject, filename, recepient):
    result = os.system('metasend -b -s "' + subject + '" -F "The XEmacs Package Smoketest <matsl@xemacs.org>" -f ' + filename +  ' -m "text/plain;charset=iso-8859-1" -e quoted-printable -t ' + recepient)

    print "Send mail with subject '%s', contents in filename '%s' to '%s'" % (subject, filename, recepient)

##     o = open(filename)
##     for line in o.readlines():
##         print line[:-1]
##     o.close()
##     return 1

    return result

# The list of where to send it ...
recipients = ['matsl@contactor.se', 'xemacs-buildreports@xemacs.org']

def mailReport(b):
    """Report about the build through a mail"""

    success = 0
    for e,r in b:
        if r <> 0:
            success = 1
            break;

    tmpmail = 'mailresult.temp'
    f = open(tmpmail, "w")
    sub = ''
    if success == 0:
        sub = '[Success] '
    else:
        sub = '[Failure] '
    sub += 'The Package Smoketest'

    f.write("""These are the results from the XEmacs Package Smoketest:

"""
)
    for e,r in b:
        f.write(' '*5 + e.ljust(15) + '-- ')
        if r:
            f.write('errors')
        else:
            f.write('ok')
        f.write('\n')
    f.write("""
     Remember that the 21.5 nomule build is disabled at the moment.
     
For details check "http://labb.contactor.se/~matsl/smoketest/logs"
-- 
This is generated by the XEmacs Package Smoketest.
"""
)
    f.close()

    for p in recipients:
        result = mail(sub, tmpmail, p)
        if result != 0:
            print "Couldn't send mail. os.system return code = " + `result`
        else:
            print sys.argv[0] + ": Mail sent to " + p

def main():
    print 'XEmacs packages smoketest started ('+ DATE + ').'
    os.chdir(BUILD_DIR + '/packages')

    builds = []
    for e in BINARIES:
        print 'Running smoketest for executable:', e
        result = build(e, TOPLEVEL_TARGETS)
        builds.append((e, result))
    
    mailReport(builds)
    
main()
