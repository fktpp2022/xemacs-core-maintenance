#### XEmacs Release Engineer module

# Copyright (C) 2001, 2002, 2003, 2004, 2005 Free Software Foundation

# Author: Stephen J. Turnbull <stephen@xemacs.org>
# Created: 2001-09-26
# Last-Modified: 2005-09-15
# Keywords: releases, maint

# This program is part of XEmacs, which is free software; you can
# redistribute it and/or modify it under the terms of the GNU General
# Public License as published by the Free Software Foundation; either
# version 2, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
# FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License
# for more details.
#
# You should have received a copy of the GNU General Public License
# along with XEmacs; see the file COPYING.  If not, write to
# the Free Software Foundation, Inc., 59 Temple Place - Suite 330,
# Boston, MA 02111-1307, USA.

#######################################################################
# ALL REVIEWERS, FEEL FREE TO MODIFY THIS FILE.  I have my personal   #
# version checked in on a CVS branch.  If it's a generic improvement, #
# a courtesy notice to <stephen@xemacs.org> would be appreciated.     #
#######################################################################

# Usage:

# This code _requires_ Python 2.  I run the Python interpreter from
# M-x shell mode.  Then I do "from xre import beta", followed by
# "beta.doit((21,5,21))" which does most of what's necessary for a
# release.  Note that by default doit() is pretty conservative about
# what it does.  You'll need to create a Developer object for yourself
# (these are in the data module xre_data.py), and possibly one or more
# Server or Access objects.  The Project, Developer, and Release classes
# aren't very orthogonal, sorry!

### Kudos:
# This program is based on Martin Buchholz's excellent Perl program `xre'.

### Apologia:
# I rewrote it in Python because I understand Python better, and I realized
# that it would take nearly as much effort to fully understand Martin's
# program as a Perl program as to rewrite it in Python form, documenting
# the parts I didn't get on first reading as I go along.

### TODO
#
# 2.  Many methods refer to xemacs; this should be abstracted.
# 4.  Martin's xre has a better way to do os.system()?
# 5.  Use try ... finally etc to make sure chdirs etc are undone?
# 6.  Add a dictionary of developer aliases to Project, remove projectAlias
#     from Developer class.  See comment in Project.updateChangeLogs.
# 7.  Release.upload now uploads to a ./pretest directory where
#     pretests are held.
#     The pretest needs to be announced, and build reports solicited.
#     The pretest would also be available on a special branch,
#     pretest-$major-$minor.  The branch would be deleted at commit
#     time, then recreated with the new release as the node.  This
#     needs to be implemented
#     Then, after the results are in, the files would be moved to the
#     parent directory.  A function to do this is implemented.
#     Pretests could be announced on xemacs-beta, and progress tracked
#     on the web site.
# 12. Need to deal with CHANGES-{beta,release} in validation procedures.
# 13. Deal with all FIXMEs.
# 18. Regularize the dryRun and verbose arguments.  (A few odd dryRuns left.)
# 20. Need to check that ssh-agent is working and/or pserver logged in.
# 21. The *Carefully functions are probably redundant now.
# 23. Make error-checking/status returns sane.
# 25. Make the Release objects self-updating.
# 26. Use the tuple notation for branches and versions throughout.
# 27. Should do make check and refuse to do uploads without engineer
#     intervention if anything less than 100%.
# 42. Access should have "get" and "put" methods, which can be aliased to
#     some sensible method.
# 43. Actually display accumulated warnings at some point!
# 44. Do more testing and submit build reports.
# 47. Filter makepatch more carefully.
# 50. Need to merge flags properly.  If explicit arg, use that; else if this
#     release defines per-routine default, use that; else if this release
#     defines global default, use that, else if Release class defines
#     per-routine default, use that; else if Release class defines global
#     default, use that; else use per-routine hard-coded default.
# 51. For uploads, verbose=1 should get a ls -l.
# 52. Many utilities don't use flags intead of separate args yet.
# 56. There are still dict arguments not converted to Flags.
# 59. Collect the formatNamedVariables in announcement generator.
# 60. Move default values from writeAnnouncements into Release constructor.
# 62. Fix the CVS tag generation description to work for stable branch, too.
# 63. Fix CHANGES parsing to pick up headers.
# 65. Parametrize test builds for different configures.
# 67. Detect broken builds and abort release process.
# 69. Refactor: automatic preparation = check out trees, create abstract, output
#     warnings; engineer documentation = update CHANGES, write $VERSION.news;
#     automatically build packages, output warnings, write $VERSION.content
#     in Web; engineer check, update Web index.content; automatically
#     commit code, tag, upload, make public, commit web, send web patch.
# 71. 
### DONE
# 70. Update xemacs_extra_name and xemacs_release_date in version.sh.
# 68. Regularize and document the announcement construction parameters.
# 66. Ensure configure is up to date before making tarbabies and testing.
# 64. Fix test build to work right with autoconf changes.
# 61. Review: are all variables initialized in write announcements?
# 58. Abstract and refactor the announcement generator.
# 57. Update the header comment.
# 55. Deal with the src/depends file per Martin.
# 54. Get rid of unnecessary shape attribute in HTML href tags.
# 53. Fix dict arg not converted to Flags bug.
# 49. Fix the flags argument not used in body bug.
# 48. Fix some cvs method bugs, including deepcopy bug in xre_data.tester.
# 46. Exclude Emacs backup files.
# 45. Quote --exclude globs in makepatch and tar commands.
# 41. Fix HTML escape utility.
# 40. Completely rewrite parseChangesFile.
# 39. Generalize getCodenameFromFile.
# 38. Break out makeUploadList method.
# 37. Set up uploads for FTP READMEs.
# 34. Create Flags class to handle global verbosity and dryRun, etc.
# 35. Improve class Access.
# 36. Implement Release.abstract (and immediately obsolete?)
# 33. Implement announcement generators for mail and HTML.
# 31. Lots of small fixes.
# 32. Move upload of READMEs from Release.upload to Release.makePublic.
# 30. Add Access for up/download of READMEs.
# 29. Unify tarball and patchkit exclude generation.
# 9.  Move the object initializations out of this file.
# 28. Should run xemacs and open an X frame as a quick test.
# 22. Move the CHANGES-file spec into the Release class.
# 29. Move versionFormat to Release class; people WILL fuck with that file.
# 24. Use Python statvfs to check free space instead of df.
# 16. Move staging directory attribute from Project to Developer class.
# 19. Remove space check from Release validation.
# 17. Regularize the dryRun and verbose arguments.  (Mostly done.)
# 8.  There should be a host class to hold info about directories and
#     anonymous user authorization.
# 15. Change dryrun argument names to "dryRun".
# 14. Use keywords not positional arguments in higher-level functions.
# 10. Update methods to pass dryRun parameters to execAnd*() functions.
# 11. Rename class Status as class Filter.
# 1.  Many methods do os.chdir(self.project.stage).  Probably this should
#     be done in initialization, once.  ## Not is better, more robust.
# 3.  Change the insane __init__ arglists to use keywords.


### imports

import sys
import os
from statvfs import F_FRSIZE, F_BAVAIL
from string import split, strip, replace
from time import strftime, gmtime, time
from re import compile, match, search, IGNORECASE
from os.path import dirname, isdir, abspath
from types import *
from copy import copy
from datetime import date


### main program

### class definitions

class Access:
    """Access to project resources.

    Initialized attributes (keyword format recommended):
        scheme    Protocol used to access the resource
                  Semantics of other attributes and methods vary with scheme
        host      Host (usually) storing the resource
        port      TCP/UDP port the host listens on for scheme
        path      Path to the resource on the host
        query     Query for the resource
        fragment  Resource fragment
        direction "upload" or "download"
        user      Account identification
        password  User authentication information
    Other attributes:
        valid     Is the Access well-formed and usable?
    Methods:
        merge     Merge attributes from the argument (which is an Access),
                  overriding existing values
        url       Generate an URL for use of methods that prefer them
        put       (initialized by scheme) Put an object to the resource
        get       (initialized by scheme) Get an object from the resource"""

    def __init__ (self,
                  scheme = None,
                  host = None,
                  port = None,
                  path = None,
                  query = None,
                  fragment = "",
                  direction = None,
                  user = None,
                  password = None):
        self.scheme = scheme
        self.host = host
        self.port = port
        self.path = path
        self.query = query
        self.fragment = fragment
        self.direction = direction
        self.user = user
        self.password = password
        self.validate()

    def validate (self):
        """Validate an Access object.
        Currently does nothing except mark the object valid."""
        self.valid = 1

    def merge (self, update):
        """Merge non-null attributes from the argument `update' (which is
        an Access), overriding existing values."""
        for attr in update.__dict__.keys():
            if update.__dict__[attr]:
                self.__dict__[attr] = update.__dict__[attr]

    def url (self):
        """Generate an URL from the Access object."""
        if self.scheme: value = self.scheme + "://"
        if self.user:
            value += self.user
            if self.password: value += (":" + self.password)
            value += "@"
        if self.host: value += self.host
        if self.port: value += (":" + self.port)
        if self.path: value += self.path
        if self.query: value += ("?" + self.query)
        if self.fragment: value += ("#" + self.fragment)
        return value

    def cvs (self, module = "", stage = "", target = ""):
        """CVS access implementation.

        This method interprets the query attribute as the CVS command, and
        the fragment attribute as a CVS tag.  The stage and module
        arguments are used when the operation is a checkout.  The target and
        (maybe) module arguments are used for a (r) tag operation."""

        if stage:            stage  = " -d " + stage
        if self.fragment:    tag    = " -r " + self.fragment
        else:                tag    = ""
        if module:           module = " " + module
        if target:           target = " " + target

        cmd = "cvs -d "
        if self.scheme == "local":
            pass
        elif self.scheme == "dummy":
            return "echo dummy cvs operation"
        elif self.scheme:
            cmd += ":" + self.scheme
            if self.host:
                if self.user:
                    cmd += ":%s@%s:" % (self.user, self.host)
                else:
                    cmd += ":%s:" % (self.host)
            elif self.user:
                raise ValueError, "user found but host inappropriate"
        else:
            # no scheme equivalent to "local"
            # FIXME is this a good idea?
            pass
        cmd += "%s %s%s%s%s%s" \
               % (self.path, self.query, stage, tag, target, module)
        return cmd


    def scp (self, source, target):

        if not target:
            target = ""
        if self.direction == 'upload' and source:
            cmd = "scp -q %s %s@%s:%s/%s" \
                  % (source, self.user, self.host, self.path, target)
        elif self.direction == 'download' and source:
            cmd = "scp -q %s@%s:%s/%s %s" \
                  % (self.user, self.host, self.path, source, target)
        else:
            raise ValueError, 'source or target specified incorrectly'
        return cmd


    def run (self, cmd):
        """Generate a shell command.  Any apostrophes in CMD should be
        escaped with a backslash.  Sets up to a known state.  Currently
        that means changing the cwd to self.path."""
        return "ssh %s@%s 'cd %s && %s'" \
               % (self.user, self.host, self.path, cmd)


class Developer:
    """Collects information about a developer.

    Initializer arguments (keyword format recommended):
        fullName         Full name of the developer for use in sigs, etc.
        comment          Description of the developer's role.
        projectAlias     Mail alias at the project, if available (user only).
        mailingAddress   Non-project (full) mailing address.
        cvsRW            CVS write access
        cvsRO            CVS readonly access
        shell            Shell access (to FTP archive)
        upload           Access for uploads (to FTP archive)
        download         Access for downloads (from FTP archive)
        stage            Staging area on local disk.
        autoconf         Program to invoke for autoconf v. 2.13
    Other attributes:
        valid            Has initialization been completed?"""
    def __init__ (self,
                  fullName = None,
                  comment = None,
                  projectAlias = None,
                  mailingAddress = None,
                  cvsRW = None,
                  cvsRO = None,
                  shell = None,
                  upload = None,
                  download = None,
                  stage = "/tmp/stage",
                  autoconf = "autoconf"):
        self.valid = 0
        self.fullName = fullName
        self.comment = comment
        self.projectAlias = projectAlias
        self.mailingAddress = mailingAddress
        self.cvsRW = cvsRW
        self.cvsRO = cvsRO
        self.shell = shell
        self.upload = upload
        self.download = download
        self.stage = stage
        self.autoconf = autoconf
        self.validate()

    def validate (self):
        """Check whether instance is ready for use.  If so, set valid true.

        If verbose, warn about incomplete or invalid entries."""
        # FIXME: currently does nothing.
        self.valid = 1

class Project:
    """Collects information about a project.

    Initializer arguments (keyword format recommended):
        alias            Short name used to construct pathnames, lowercase.
        fullName         Official name of the project.
        mailDomain       Domain where developers receive mail.
        homePage         URL of home page.
        cvsModule        Name of the CVS module for checkouts.
        cvsRW            CVS write access.
        cvsRO            CVS readonly access.
        shell            Shell access (to FTP archive).
        upload           Access for uploads (to FTP archive).
        download         Access for downloads (from FTP archive).
        sourceSize       Approximate disk usage (MB) of distribution.
        buildSize        Approximate disk usage (MB) with generated files.
        uploadSize       Approximate disk usage (MB) of upload files.
        versionFile      Name of file containing version information.
        excludeFiles     Dictionary of lists of globs to be excluded
                         Keys are 'always', 'patch', 'tarball', 'generated'
    Attributes:
        valid            Can the object be used?"""

    def __init__ (self,
                  fullName,
                  alias,
                  mailDomain,
                  homePage,
                  sourceSize,
                  buildSize,
                  uploadSize,
                  versionFile,
                  cvsModule,
                  cvsRW = None,
                  cvsRO = None,
                  shell = None,
                  upload = None,
                  download = None,
                  excludeFiles = { 'always' : [], 'patch' :[],
                                   'tarball' : [], 'generated' : [] } ):
        self.valid = 0
        self.alias = alias
        self.fullName = fullName
        self.homePage = homePage
        self.mailDomain = mailDomain
        self.cvsModule = cvsModule
        self.cvsRW = cvsRW
        self.cvsRO = cvsRO
        self.shell = shell
        self.upload = upload
        self.download = download
        self.sourceSize = sourceSize
        self.uploadSize = uploadSize
        self.buildSize = buildSize
        self.versionFile = versionFile
        self.excludeFiles = excludeFiles
        self.validate()

    def validate (self):
        """Check whether instance is ready for use.  If so, set valid true.

        If verbose, warn about incomplete or invalid entries.
        FIXME: currently does nothing."""
        self.valid = 1


class Flags:
    """Flags to pass to various functions.  Flags are named by strings.
    Defaults are zero.  Methods are

        val(flag)      returns flag value
        set(flag,val)  set flag to val

    Globally defined flags include:
        verbose    message verbosity (nonnegative integer)
        dryRun     whether to actually execute or not (Boolean)
        noNet      don't do operations requiring a network connection (Boolean)
        dontAsk    don't do operations requiring operator response (Boolean)

    Initialize with a Flags object or a dictionary.
    """

    def __init__ (self, initializer):
        if isinstance(initializer,DictionaryType):
            self.data = initializer
        elif isinstance(initializer,Flags):
            self.data = initializer.data
        else:
            raise TypeError, "invalid Flags initializer: %s" % initializer
        self.validate()

    def validate (self):
        self.valid = 1

    def val (self, flag):
        if not isinstance(flag,StringType):
            raise TypeError, "invalid Flags flagname: %s" % flag
        if self.data.has_key(flag):
            return self.data[flag]
        else:
            return 0

    def set (self, flag, val):
        if not isinstance(flag,StringType):
            raise TypeError, "invalid Flags flagname: %s" % flag
        self.data[flag] = val


class Release:
    """Represents a release of a software project.

    Successful instantiation of a release creates an object with methods
    for finalizing the release in CVS with appropriate ChangeLog entries,
    tagging the tree, rolling distribution tarballs, uploading them, and
    announcing the release.  FIXME: It should execute these, and also
    produce a state object that will allow restarting the process if it
    stalls in an idempotent way.

    All paths below are relative to the project staging directory.

    Initializer arguments:
        cvsTag                 CVS branch tag for checkout and update.
        version                Tuple giving current version. #### obsolete
        ancestorVersion        Tuple giving version from which branch forked.
        codenameFile           Path to file containing version/codename pairs.
        project                Project object.
        engineer               Developer object.
        isBeta                 0 for public release, 1 for beta release.
                               Defaulted according to odd/even rule, but can be
                               overridden explicitly.
        changesFile            Defaulted according to odd/even rule (_not_
                               isBeta), but can be overridden explicitly.
        branchPointTag         Tag to branch from for initial public release.
        versionStandardFields  Variable names expected to be in version.sh.
                               Initializations written to file in order of this
                               attribute, followed by versionRogueFields.
        versionRequiredFields  Variable names required in version.sh.
        reliability            Used by writeAnnouncements.
        announceAddress
        intro                  Used by writeAnnouncements.
        news                     The defaults for these are hard-coded.
        blurb                    If the argument is None, the defaults will
        disclaimer               be used.  If you want to have an empty
        download                 part, use the empty string.
        
    Attributes:
        previousVersion        Tuple giving previous version.
        versionString          String in dotted triple format (1.2.3),
                               indicates current version.  #### advisory?
        stem                   Stem of names, eg, root of distribution tree.
        previousStem
        versionDir             Directory on upload host for this series.
        herald                 String announcing release in one line.
        reallyCheckout         Kludge to substitute local cp for cvs checkout.
        warnings               Warnings accumulated over the build.
        errors                 Serious errors accumulated over the build.
        versionRogueFields     Unknown fields found in version.sh.
        preamble               Announcement variables
        postamble                which probably should
        header                   not be changed.
    Public methods:
        prepare                Create a clean source tree, updated to current
                               state of CVS branch, verify consistency.
        finalize               Finalize by adding appropriate ChangeLogs and
                               incrementing version in version.sh.
        abstract               Scarf ChangeLogs etc for use in announcements.
        package                Make tarball(s), patches, PGP signatures, ready
                               for upload.
        check                  Do consistency testing.
        tag                    Tag the CVS repository.  Expects to find a fresh
                               branch for a .0 release.
        upload                 Upload tarball(s), patch, and PGP signatures to
                               distribution host.
        announce               Post announcements to (eg) xemacs-announce,
                               the home page, and FreshMeat.
        doit                   Perform the above actions in order."""


    def __init__ (self,
                  cvsTag,
                  ancestorVersion,
                  codenameFile,
                  project,
                  engineer,
                  versionStandardFields,
                  versionRequiredFields,
                  tagTail = None,
                  isBeta = None,
                  changesFile = None,
                  branchPointTag = None,
                  download = None,
                  blurb = None,
                  news = None,
                  intro = None,
                  disclaimer = None,
                  reliability = None,
                  announceAddress = None
                  ):
        self.valid = 0
        self.state = None
        self.project = project
        self.engineer = engineer
        self.cvsTag = cvsTag
        if tagTail is None:
            self.tagTail = ""
        else:
            self.tagTail = tagTail
        self.version = None
        self.ancestorVersion = ancestorVersion    # redundant?
        self.codenameFile = codenameFile
        self.isBeta = isBeta
        self.changesFile = changesFile
        self.branchPointTag = branchPointTag
        self.versionStandardFields = versionStandardFields
        self.versionRequiredFields = versionRequiredFields
        self.warnings = []
        self.reliability = reliability
        self.announceAddress = announceAddress
        self.download = download
        self.blurb = blurb
        self.news = news
        self.intro = intro
        # we deliberately don't provide APIs to change these
        self.header = None
        self.preamble = None
        self.postamble = None
        self.disclaimer = disclaimer

    # need a function to validate version in a tree
    def setVersion (self, version):
        """Set version information for a release object.

        self is a Release object.
        version is a version spec, normally a tuple of integers.
        Also sets some information derived from version if not specified."""

        self.version = version
        p = self.project

        if version[2]:
            self.previousVersion = version[0:2] + (version[2]-1,)
        else:
            self.previousVersion = ancestorVersion
        self.versionString = "%d.%d.%d" % version
        self.stem = "%s-%d.%d.%d" % ((p.alias,) + self.version)
        self.previousStem = "%s-%d.%d.%d" % ((p.alias,) + self.previousVersion)
        self.versionDir = "%s-%d.%d" % ((p.alias,) + self.version[0:2])
        if self.isBeta == None:
            self.isBeta = self.version[1] % 2
        if self.changesFile != None:
            pass
        elif self.version[1] % 2:
            self.changesFile = "CHANGES-beta"
        else:
            self.changesFile = "CHANGES-release"


    def doit (self, version, reallyCheckout=0, dontSign=0):
        """Automated release procedure.

        self is a Release object.
        version is a version spec, normally a tuple of integers.
        reallyCheckout is an integer:
        0 -> check out from CVS repository,
        1 -> reuse an existing tree verbatim,
        2 -> copy a local tree.
        dontSign is tri-state:
        0 -> make tarballs and sign gzip files with GnuPG (ASCII armored),
        1 -> fake the signatures (avoid repeated entry of the passphrase),
        2 -> do not make tarballs or try to sign anything."""
        # Most of these take some kind of dry run parameter, which
        # defaults according to stability of implementation.  False (0)
        # means "full steam ahead", execute a standard release.  However,
        # there may be degrees of dry run, see the doc for each function.
        defaultFlags = Flags({ 'dryRun'  : reallyCheckout,
                               'dontAsk' : dontSign,
                               'noNet'   : 0,
                               'verbose' : 0 })
        packageFlags=Flags(defaultFlags)
        packageFlags.set('verbose',2)

        self.setVersion(version[0:3])
        if len(version) == 4:
            self.tagTail = "rc%d" % version[3]
        self.validate()
        self.prepare(flags=defaultFlags)
        self.finalize()
        self.abstract()
        self.package(flags=packageFlags)
        self.check()
        print "The automated portion is done.  The rest is a dry run."
        self.tag()
        self.upload()
        self.makePublic()
        self.announce()
        print """Now apply methods
        tag (flags={'dryRun':0})
        upload (flags={'dryRun':0})
        makePublic (flags={'dryRun':0})
        announce (flags={'dryRun':0})
to the Release object in order."""


    def validate (self):
        """Check whether instance is ready for use.  If so, set valid true.

        If verbose, warn about incomplete or invalid entries.
        FIXME: currently does almost nothing."""

        self.valid = 1
        if not self.engineer.valid:
            print "Error: engineer of release invalid."
            self.valid = 0
        if not self.codenameFile:       # FIXME: validate file readability.
            print "Error: no codename file."
            self.valid = 0
        # check only version[0] because version string didn't match
        # r"\d+\.\d+\.\d+"
        if not self.version[0]:
            print "Error: version string invalid."
            self.valid = 0
        if not self.project.valid:
            print "Error: project of release invalid."
            self.valid = 0

    def prepare (self, flags=Flags({})):
        """Create clean source trees for current and previous release.

        Update to current state of relevant CVS branch, and verify
        consistency.

        dryRun is an integer with mostly execAndTrace (q.v.) semantics.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        # Initialize locals
        p = self.project
        e = self.engineer
        dryRun = flags.val('dryRun')
        verbose = flags.val('verbose')

        # CD to an appropriate staging area.  Check space and modes.
        if verbose: print "XRE> Preparing a source tree in " + e.stage
        os.chdir(e.stage)

        # 1. Remove existing trees and GPG signatures
        if verbose: print "XRE> 1. Remove existing trees and check space"
        # FIXME: should check for tarball if noNet
        execAndTrace("rm -rf " + self.previousStem)
        execAndTrace("rm -f *%d.%d.%d*.asc" % self.version)
        if dryRun == 0:
            execAndTrace("rm -rf " + self.stem)
            execAndTrace ("rm -f *%d.%d.%d*.tar*" % self.version)
            # .patch immediately follows version
            execAndTrace ("rm -f *%d.%d.%d.patch*" % self.version)
            # FIXME: this works here, but it's not the right thing
            # need merge/override/default operations
            flags.set('raiseOnInsufficient', 1)
            self.checkNoSpace(flags=flags)
        else:
            self.checkNoSpace(flags=flags)

        # 2. Checkout the current tip of the CVS branch.  (Theoretically
        #    we could reuse a work area, but this is safest.)
        access = copy(p.cvsRO)
        access.merge(e.cvsRO)
        access.query = "checkout -P"    # Prune empty directories
        access.fragment = self.cvsTag
        
        if dryRun == 0:
            updateCarefully(access.cvs(stage=self.stem,module=p.cvsModule))
        else:
            # FIXME: need to barf here if the checked-out tree doesn't exist.
            pass

        if verbose: print "3. (Omitted, probably deprecated.)"
        # 3. Check that version.sh is consistent with (ie, immediate
        #    predecessor of) the release in preparation.
        #    Note: done in method finalize()

        # 4. Prepare the previous release tree.  (FIXME: For x.y.0 releases,
        #    use ancestorVersionString.)
        if self.isBeta:
            previousTarball = self.previousStem + ".tar.gz"
        else:
            previousTarball = self.previousStem + "-src.tar.gz"

        if not os.access(previousTarball,os.R_OK):
            access.fragment = "r%d-%d-%d" % self.previousVersion
            updateCarefully(access.cvs(stage=self.previousStem,
                                       module=p.cvsModule))
        else:
            execAndTrace("tar xvzf " + previousTarball)

        # 5. check for a x.y.z.news file, and slurp it in if present
        if os.access ("%d.%d.%d.news" % self.version, os.R_OK):
            f = open ("%d.%d.%d.news" % self.version)
            self.news = f.read()
            f.close()

    ## Finalizing the CVS tree

    # Finalizing is different depending on whether the release is a beta
    # release or a public release.

    # In the case of a beta release, the tree remains open to commits, so
    # there is some possibility of a developer committing while the
    # release is in process.  In periods of active development, the
    # release engineer is fairly likely to be out of synch with other
    # developers.  For this reason, the CVS repository is considered
    # authoritative, and the procedure updateCarefully is used to ensure
    # that the repository is in a more or less consistent state before
    # constructing the distribution.  At that point the tree is tagged
    # based on the local workspace.

    # For a public release, things are simpler.  The release engineer is
    # assumed to maintain control of the tree, and thus the local
    # workspace is considered authoritative.  This is implemented by
    # committing the local state to the repository, and tagging.

    # A tricky case is where the public release is the initial release of
    # a version.  Then a branch must be created, rooted at a branch-point
    # tag.  The initial release need not (and probably will not) occur at
    # the branch point.

    # Finally, release markers are added to all ChangeLogs and the tags
    # are checked for consistency, and the ChangeLogs are committed and
    # retagged with the release tags.  N.B.  Martin uses a somewhat
    # different strategy here, it seems.

    def finalize (self, flags={ 'dryRun' : 0, 'verbose' : 1 }):
        """Update configure, heralds in ChangeLogs, and version in version.sh.

        Generate release announcements.

        Do _not_ commit or tag here because that is externally visible."""

        flags = Flags(flags)
        dryRun = flags.val('dryRun')
        verbose = flags.val('verbose')

        if verbose:
            print "Updating configure:  ",
        # NB: cvs will not commit unless it's different (according to diff)
        os.chdir(self.engineer.stage + "/" + self.stem)
	execAndTrace(self.engineer.autoconf)
        if verbose:
            print "done."

        if verbose:
            print "Constructing herald:  ",
        self.codename = self.getCodenameFromFile(self.version, flags)
        if self.codename:
            self.herald = 'XEmacs %s "%s" is released.' \
                          % (self.versionString, self.codename)
        else:
            self.warnings.append("couldn't determine codename")
            self.herald = 'XEmacs %s is released.' % (self.versionString)
        if verbose:
            print self.herald

        if verbose:
            print "Updating ChangeLogs ..."
        self.updateChangeLogs()

        if verbose:
            print "Updating version file ..."
        self.parseVersionFile()
        self.validateVersionDictionary()
        self.writeVersionFile()

        if verbose:
            print "Generating announcements ..."
        self.writeAnnouncements()


    def abstract (self, flags=Flags({})):
        """Create documentation for release announcements.
        Extract recent logs and other info useful in announcements.
        Write them to files in the staging directory.

        Depends on `finalize' to determine codename."""

        dryRun = flags.val('dryRun')
        noNet = flags.val('noNet')
        verbose = flags.val('verbose')
        
        p = self.project
        e = self.engineer

        download = copy(p.download)
        download.merge(e.download)

        os.chdir(e.stage)

        # Down and update FTP READMEs for public releases.
        for filename in ['.message','README']:
            localname = self.versionString+"."+filename

            if os.access (localname, os.W_OK) or os.access (".", os.W_OK) \
               and not os.access (localname, os.F_OK):
                cmd = download.scp (source=filename, target=localname)
                execAndTrace (cmd, dryRun + noNet, verbose)
            else:
                print "Couldn't update %s: not writable." % filename

            # FIXME: global replace is not what we want here
            if os.access (localname, os.R_OK):
                f = open (localname)
                old = f.read ()
                f.close ()
                new = replace (old, "%d.%d.%d" % self.previousVersion,
                               self.versionString)
                f = open (localname, "w")
                f.write (new)
                f.close ()
            else:
                print "Couldn't update %s: not readable." % filename

        re0 = r'XEmacs.* (\d+)\.(\d+)(\.|-beta)(\d+).*is released'
        re1 = r'^to( XEmacs)? (\d+)\.(\d+)\.(\d+) "(.+)"$'
        os.chdir(e.stage + "/" + self.stem)

        # handle CHANGES-{beta,release}
        lines = ['Brief summary of Changes to %s "%s"\n\n' %
                 (self.versionString,self.codename)]
        if self.isBeta and os.access ("CHANGES-beta", os.W_OK):
            changesFile = "CHANGES-beta"
        else:
            changesFile = "CHANGES-release"
        # FIXME: handle missing or empty changesFile
        f = open (changesFile, "r")
        line = f.readline()
        if verbose > 1:
            print line
        m = match(re1, line)
        while line and not m:
            line = f.readline()
            if verbose > 1:
                print line
            m = match(re1, line)
        # codename may have a trailing gloss
        # FIXME: this test is badly broken
        if (not match(m.group(5),self.codename) or
            int(m.group(4)) != self.version[2] or
            int(m.group(3)) != self.version[1] or
            int(m.group(2)) != self.version[0]):
            # FIXME: should be able to make this exception a warning
            if int(m.group(4)) != self.version[2] - 1:
                raise ValueError, "Incorrect version in " + changesFile
            else:
                # FIXME: should collect serious warnings in a list for
                # regurgitation at end
                print changesFile + " is incomplete!  Don't upload!!"
        line = f.readline()
        while line:
            if verbose > 1:
                print line
            # FIXME: maybe this should be less fuzzy
            m = match(re1, line)
            if m:
                break
            else:
                lines.append(line)
                line = f.readline()
        f.close()

        # handle ChangeLogs
        for log in self.findChangeLogs ("."):
            if verbose > 0:
                print log
            # consistent with Martin's format
            lines.append("-------- ChangeLog entries from %s --------\n\n" \
                         % log)
            f = open(log,"r")
            line = f.readline()
            while line:
                if verbose > 1:
                    print line
                # FIXME: maybe this should be less fuzzy
                m = search(re0, line)
                if (m and
                    (int(m.group(4)) != self.version[2] or
                     int(m.group(2)) != self.version[1] or
                     int(m.group(1)) != self.version[0])):
                    lines = lines[:-2]
                    break
                else:
                    lines.append(line)
                    line = f.readline()
            f.close()
        f = open ("%s/%d.%d.%d-Abstract" % ((e.stage,) + self.version), "w")
        for line in lines:
            f.write(line)
        f.write("""\
<!-- Keep this comment at the end of the file
Local variables:
mode: xml
sgml-omittag:nil
sgml-shorttag:nil
sgml-namecase-general:nil
sgml-general-insert-case:lower
sgml-minimize-attributes:nil
sgml-always-quote-attributes:t
sgml-indent-step:2
sgml-indent-data:t
sgml-parent-document:("../template.html" "html" "body" "table" "tr" "td")
sgml-exposed-tags:nil
sgml-local-catalogs:nil
sgml-local-ecat-files:nil
End:
-->
""")
        f.close()


    def package (self, flags=Flags({})):
        """Create distribution ready for upload.

        Distribution includes patch, tarball(s), and PGP signatures.

        Flags observed are verbose, dontAsk, and dryRun."""

        dryRun = flags.val('dryRun')
        dontAsk = flags.val('dontAsk')
        verbose = flags.val('verbose')
        
        if dryRun and verbose:
            print "Dry run, not making tarballs."
        elif dontAsk and verbose:
            print "Dry run, making tarballs but not signing."
        
        # cd to staging directory
        os.chdir(self.engineer.stage)

        # make patch
        # do it before making tarballs, which generates .elcs and .infos
        newspace = self.stem
        oldspace = self.previousStem
        patchkit = self.previousStem + "-" + self.versionString + ".patch"

        findcmd =  "find . -name CVS -prune -or -type f -print > MANIFEST"

        if verbose:
            print "cd to " + self.previousStem
        os.chdir(self.previousStem)
        execAndTrace(findcmd, dryRun, verbose)

        if verbose:
            print "cd to ../" + self.stem
        os.chdir("../" + self.stem)
        execAndTrace(findcmd, dryRun, verbose)

        os.chdir("..")

        cmd = "makepatch --diff 'diff --text -u' --verbose"
        for glob in self.project.excludeFiles['always'] \
                    + self.project.excludeFiles['patch'] \
                    + self.project.excludeFiles['generated']:
            cmd += " --exclude '%s'" % glob
        cmd += " %s %s > %s" % (oldspace,newspace,patchkit)
        # FIXME: makepatch should generate the following output:
        # Processing the filelists ...
        # Collecting patches ...
        #   167 files need to be patched.
        #   2 files need to be created.
        #   1 file needs to be removed.
        #   247 files were excluded.
        # Cleaning up...
        execAndTrace(cmd, dryRun, verbose)
        execAndTrace("gzip --best --force " + patchkit, dryRun, verbose)

        # 3.  Make tarballs.
        self.makeTarballs(self.stem,self.isBeta,dryRun,verbose)

        # 4.  PGP sign tarball(s) and patch.
        # Unfortunately, it doesn't seem possible to batch this.
        if dontAsk:
            cmd = 'for i in *' + self.versionString + \
                  '*.gz; do echo "Faked signature" >$i.asc; done'
        else:
            cmd = 'for i in *' + self.versionString + \
                  '*.gz; do gpg --armor --detach-sign $i; done'
        execAndTrace(cmd, dryRun, verbose)


    def check (self, flags=Flags({})):
        """Test the distribution.

        Unpack the tarball(s), apply the patch, recursively diff, build
        current.  gunzip everything.  Verify the signatures.

        `dryRun' argument is ignored."""
        if 0:                           # not ready for prime time
            # Procedure:
            # 1. Download old full tarball.  Unpack.
            # 2. Unpack new full tarball.
            # 3. Patch old tree.  Diff against new.  Remove old tree.
            # 4. Move new tree.  Unpack disaggregated tarballs.  Diff.
            # 5. tar tf full.tar.gz | sort > full.manifest
            #    (for f in pars; do tar tf $f; done) | sort > union.manifest
            #    uniq -d union.manifest should be empty
            #    diff full.manifest union.manifest should be empty
            # 6. ./configure --prefix=$staging/install; make; make check;
            #    make install
            # 7. gzip -t *.gz
            # 8. Verify signatures.
            #    for i in *.gz; do gpg --verify $i.asc $i; done
            # 9. print out versions and stuff for hand-checking.
            pass
        else:
            os.chdir(self.engineer.stage)
            print "You need to do release.check() by hand."


    def tag (self, flags={ 'dryRun' : 1, 'verbose' : 2}):
        """Commit and tag the CVS repository.

        NB: Expects to find a fresh branch already made for a .0 release.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        p = self.project
        e = self.engineer
        flags = Flags (flags)
        verbose = flags.val('verbose')
        dryRun = flags.val('dryRun')
        if flags.val('noNet'):
            dryRun = 1

        tag = copy(p.cvsRW)
        tag.merge(e.cvsRW)
        tag.query = "tag"
        releaseTag = ("r%d-%d-%d" % self.version) + self.tagTail

        rtag = copy(tag)
        rtag.fragment = releaseTag
        # cvs rtag is currently broken; doesn't chase symlinks to Root
        rtag.query = "tag -F"
        movingTag = "r%d-%d-current-beta" % self.version[:2]

        commit = copy(tag)
        commit.query = "commit -m'%s'" % (self.herald,)

        if dryRun:                           # not ready for prime time
            print "Dry run, not executing commit and tag operations."
            self.warnings.append("""\
Commit changed files (ChangeLogs and version.sh, maybe CHANGES-beta or
CHANGES-release, configure, or src/depend) and tag Repository:
1. mv configure configure.save; autoconf; if diff configure configure.save;
   then rm configure.save; cvs commit configure; else mv configure.save
   configure; fi (FIXME: unimplemented
   Should be able to do this with a cvs update after autoconf, or a
   cp and diff strategy (this is better, can do without net).)
2. for file in changedFiles: # necessary because of cvs.xemacs.org fuckage
      %s
3. cvs update, checking for any changes or modification
4. %s
5. %s

Run the beta version of this function with `release.tag(flags={'dryRun':0})'.
""" \
            % (commit.cvs(target="file"),
               tag.cvs(target=releaseTag),
               rtag.cvs(target=movingTag,module=p.cvsModule)))

        os.chdir(e.stage + "/" + self.stem)
        
        changedFiles = [ "version.sh", "configure", "src/depend" ]
        changedFiles += self.findChangeLogs(".")
        # FIXME the interface here should be
        # execAndFilter(commit.cvs(),commitCarefullyFilter)
        # similarly for updateCarefully()
        for file in changedFiles:
            commitCarefully(commit.cvs(target=file), dryRun, verbose)
        execAndTrace(tag.cvs(target=releaseTag), dryRun, verbose)
        if self.isBeta:
            execAndTrace(rtag.cvs(target=movingTag,module=p.cvsModule),
                         dryRun, verbose)
        if dryRun and verbose:
            print self.warnings[-1]


    def upload (self, flags={ 'dryRun' : 1, 'verbose' : 2 }):
        """Upload distribution to primary distribution host.

        Distribution includes tarball(s), patch, and PGP signatures.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        flags = Flags (flags)
        dryRun = flags.val ('dryRun')
        verbose = flags.val('verbose')
        if flags.val('noNet'):
            dryRun = 1

        if dryRun:
            print """Dry run: not executing uploads.

Run the beta version of this function with `release.upload(flags={'dryRun':0})'."""

        # generic config
        e = self.engineer
        os.chdir(e.stage)

        # set up Accesses
        shell = copy(self.project.shell)
        shell.merge(e.shell)
        upload = copy(self.project.upload)
        upload.merge(e.upload)

        # execute commands relative to the distribution directory
        shell.path += "/" + self.versionDir
        upload.path += "/" + self.versionDir

        # Upload distribution
        if self.isBeta:
            tmpdir = "tmp"
        else:
            tmpdir = "pretest"

        latest = "LATEST.IS." + self.versionString + " " \
                 + "LATEST-IS-" + self.versionString + " "

        uploads, uploadlist = self.makeUploadList()

        # paranoia re premature access
        for f in uploadlist:
            if verbose > 0: print "chmod 0600 " + f
            os.chmod(f,0600)

        for cmd in [
            shell.run("mkdir -p %s && cd %s && rm -f %s" \
                      % (tmpdir, tmpdir, uploads)),
            upload.scp(source=uploads,target=tmpdir+"/"),
            shell.run("rm -f %s %s" % (uploads, latest))
            ]:
            execAndTrace(cmd, dryRun, verbose)


    def makePublic (self, flags=Flags({ 'dryRun' : 2, 'verbose' : 2 })):
        """Maybe move distribution to public directory,and timestamp.

        Distribution includes tarball(s), patch, and PGP signatures.

        `dryRun'==0 means stamp and move.  `dryRun'==1 means stamp only.
        `dryRun'==2 means do nothing.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here.

        FIXME: this overload of dryRun is too tricky."""

        # handle args
        flags = Flags(flags)
        verbose = flags.val('verbose')
        dryRun = flags.val('dryRun')
        if flags.val('noNet'):
            dryRun = 1

        # abbreviations
        e = self.engineer
        p = self.project

        # Accesses
        upload = copy (p.upload)
        upload.merge (e.upload)
        shell = copy (p.shell)
        shell.merge (e.shell)

        # on upload host
        # Upload FTP READMEs for public releases.
        # FIXME: this should go below the uploads, which should trap errors
        for filename in ['.message','README']:
            localname = self.versionString+"."+filename
            if os.access (localname, os.R_OK):
                cmd = upload.scp(source=localname, target=filename)
                execAndTrace(cmd, dryRun, verbose)
            else:
                print "Can't upload %s: not found." % filename

        if self.isBeta:
            # Adrian (it looks like) changed this
            #distdir = "beta/%s/" % (self.versionDir,)
            distdir = "beta/"
            tmpdir = distdir + "tmp"
        else:
            distdir = "%s/" % (self.versionDir,)
            tmpdir = distdir + "pretest"
        latest = "LATEST.IS.%s LATEST-IS-%s" \
                 % (self.versionString,self.versionString)

        os.chdir(e.stage)

        uploads, uploadlist = self.makeUploadList()

        # FIXME: use of "../" sucks badly
        cmd = shell.run("cd %s && chmod 0600 %s && mv %s %s" \
                        % (tmpdir,uploads,uploads,"../"))
        execAndTrace(cmd, dryRun, verbose)

        # 7. Timestamps in the right order...
        remotecmd =   "cd " + distdir \
                    + " && rm -f LATEST?IS*" \
                    + " && touch " + latest + " && sleep 1"
        # Martin's order.  Why is this "right"?
        #remotecmd +=   " && touch " + pgpFiles + " && sleep 1" \
        #             + " && touch " + patchkit + " && sleep 1" \
        #             + " && touch " + tarballs + " && sleep 1" \
        #             + " && chmod 444 " + uploads
        remotecmd +=  " && touch " + uploads + " && chmod 444 " + uploads

        execAndTrace (shell.run (remotecmd), dryRun, verbose)


    def announce (self, flags={ 'dryRun' : 1 }):
        """Post announcements.

        Relevant channels include xemacs-announce, the home page, and
        FreshMeat.

        This function may require access to the Internet.
        Do not initialize, set, or update any global variables here."""

        flags = Flags(flags)
        dryRun = flags.val('dryRun')
        verbose = flags.val('verbose')

        if dryRun:                      # not ready for prime time
            print """Dry run: not posting announcements.
You must implement each step of release.announce() by hand.
Post the announcement to the home pages (Martin has this automated, how?),
./index.content, ./Releases/index.content, and ./Releases/$VERSION.content.
Update /pub/xemacs/{.message,README} on FTP site by ssh and sed.  Or see
updateFtpREADMEs and updateFtpMessage below.
Post Release Manager Activity Report to xemacs-beta.
Post to xemacs-beta (for betas and prereleases) and to xemacs-announce
(for public releases).  Also notify FreshMeat for public releases."""
        else:
            os.chdir(self.engineer.stage)
            print \
"""You must execute release.announce() by hand.
Post the announcement to the home pages (Martin has this automated, how?),
./index.content, ./Releases/index.content, and ./Releases/$VERSION.content.
Update /pub/xemacs/{.message,README} on FTP site by ssh and sed.  Or see
updateFtpREADMEs and updateFtpMessage below.
Post Release Manager Activity Report to xemacs-beta.
Post to xemacs-beta (for betas and prereleases) and to xemacs-announce
(for public releases).  Also notify FreshMeat for public releases."""

    ### Internal methods

    def checkNoSpace (self, flags=Flags({'verbose' : 2,
                                         'raiseOnInsufficient' : 0})):
        """Check whether space available is sufficient for building a release.

        Returns true if space insufficient, otherwise false.
        `raiseOnInsufficient' if true means raise an error condition rather
        than return.  If `verbose', print OK status.  `dryRun' is ignored.

        This only works on Unix.  If invoked on another platform and verbose > 0,
        reports a warning that the method is a dummy."""

        flags = Flags(flags)
        verbose = flags.val('verbose')
        raiseOnInsufficient = flags.val('raiseOnInsufficient')

        try:
            vfsstat = os.statvfs(self.engineer.stage)
            avail = vfsstat[F_BAVAIL]/((1024*1024)/vfsstat[F_FRSIZE])
            # We need space for the full previous source tree, plus the current
            # source and generated files, plus the tarballs for upload.
            # Add 20% safety factor.
            # This is approximately correct for betas, which add 10MB for the
            # .elc and .info files, but lose 10MB of tarballs, too.
            # Currently ~175MB.
            p = self.project
            needs = 6*(2*p.sourceSize + p.buildSize + p.uploadSize)/5
            format = "insufficient staging space (%d) for release (needs %d)."
            if (needs > avail):
                print format % (avail,needs)
                if raiseOnInsufficient:
                    raise ValueError, "Aborting!"
                else:
                    return 1
            elif verbose:
                print "XRE>    ... Space OK (%s/%s)." % (avail,needs)
            return 0
        except AttributeError:
            if verbose > 0:
                print "XRE>    ... Can't check space, please pray."
            return 0

    # FIXME: learn to use string ops on the list (join?) so that returning
    # a redundant tuple is unneccesary.
    def makeUploadList (self, flags=Flags({ 'dryRun' : 1, 'verbose' : 2 })):
        """Make list of uploads for use of upload and makePublic.
        Returns a tuple of a string and a list."""

        flags = Flags(flags)
        dryRun = flags.val('dryRun')
        verbose = flags.val('verbose')

        patchkit = self.previousStem + "-" + self.versionString + ".patch.gz"

        if self.isBeta:
            uploadlist = [
                self.stem + ".tar.gz",
                patchkit
                ]
        else:
            uploadlist = [
                self.stem + ".tar.gz",
                self.stem + "-src.tar.gz",
                self.stem + "-elc.tar.gz",
                self.stem + "-info.tar.gz",
                patchkit
                ]
        tarballs = ""
        pgpFiles = ""
        for f in uploadlist[:]:
            if not f == patchkit:       # treat specially in timestamping
                tarballs += " " + f
            pgpFiles += " " + f + ".asc"
            uploadlist.append(f + ".asc")
        tarballs = tarballs[1:]
        pgpFiles = pgpFiles[1:]

        # don't forget patchkit here
        return (tarballs + " " + patchkit + " " + pgpFiles, uploadlist)


    # This is very XEmacs-specific and probably should be moved out of here.
    # FIXME: doesn't respect dryRun
    def makeTarballs (self, dir, fullOnly=0, dryRun=-1, verbose=2):
        """Make distribution tarballs for XEmacs.

        Always make the full source + compiled Lisp + Info tarball.
        If fullOnly is false, also make the disaggregated source-only,
        elc, and info tarballs."""

        # prep
        e = self.engineer
        p = self.project

        # ensure configure is up to date
        if verbose:
            print "Updating configure:  ",
        # NB: cvs will not commit unless it's different (according to diff)
        os.chdir(e.stage + "/" + self.stem)
	execAndTrace(self.engineer.autoconf)
        if verbose:
            print "done."
        os.chdir(e.stage)

        def makeTarball (tarball, arguments, verbose = 1):
            if os.access(tarball,os.F_OK):
                os.unlink(tarball)
            cmd = "tar --create --file " + tarball + arguments
            execAndTrace(cmd)
            if os.access(tarball+".gz",os.F_OK):
                os.unlink(tarball+".gz")
            execAndTrace("gzip --best --force " + tarball)

        excludeAlways  = ""
        for glob in p.excludeFiles['always'] + p.excludeFiles['tarball']:
            excludeAlways += " --exclude '%s'" % glob
        excludeGenerated = ""
        for glob in p.excludeFiles['generated']:
            excludeGenerated += " --exclude '%s'" % glob

        # sanity check
        os.chdir (e.stage)
        if not isdir(dir):
            raise TypeError, dir + " is not a directory."

        if not fullOnly:
            # make src tarball first
            tarball = dir + "-src.tar"
            targets = " " + dir
            makeTarball(tarball,excludeAlways+excludeGenerated+targets)

        # build and clean leaving .elcs and .infos
        # FIXME: *must* check error returns!!
        # FIXME: all of these flags should be configured in Release and
        # Project objects ESPECIALLY WITH autobumpf 2.13/2.5x CONFLICT!!
        additionalConfigureFlags = " --enable-sound=none"
        testXEmacsAuto = " && make check"
        testXEmacsOnX = " && LC_ALL=C src/xemacs -vanilla" \
                           + " -eval '(sleep-for 2)' -kill"
        ret = execAndTrace("cd %s" % dir \
                           + " && ./configure --enable-mule" \
                           + " --enable-dialogs=athena" \
                           + " --enable-widgets=athena" \
                           + " --with-athena=xaw" \
                           + " --enable-pdump" \
                           + additionalConfigureFlags \
                           + " && make depend" \
                           + " && make" \
                           + testXEmacsAuto \
                           + testXEmacsOnX \
                           + " && make distclean")
        # FIXME: a broken make doesn't seem to return true
        self.warnings.append("Error return (%s) from build!" % (ret.code))

        # make full tarball
        tarball = dir + ".tar"
        targets = " " + dir
        makeTarball(tarball,excludeAlways+targets)

        if not fullOnly:
            # make elc and info tarballs
            tarball = dir + "-elc.tar"
            targets = " `find " + dir + " -name '*.elc'`"
            makeTarball(tarball,excludeAlways+targets)

            tarball = dir + "-info.tar"
            targets = " " + dir + "/info"
            makeTarball(tarball,excludeAlways+targets)


### Clean new utilities
        
    ## update public information and create announcements

    # README and .message at FTP archive
    # FreshMeat entry
    # index.content, Releases/index.content; Releases/$version.content
    # mail announcement

    def getEditFtpREADMEs (self, dryRun=0, verbose=2):
        """Update ftp://ftp.xemacs.org/pub/xemacs/{README,.message}.

        The local filenames are prefixed with the version string and '.'.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        # abbreviations
        e = self.engineer
        s = self.project.download
        # FIXME: this needs to be made into an Access
        login = s.user + "@" + s.host

        # define and initialize a Filter
        def filterFunction (line, filter):
            m = match(filter.regexp,line)
            if m:
                filter.matchCount += 1
                filter.text += "%s%d%s\n" % (m.group(1),
                                             filter.releaseVersion,
                                             m.group(2))
            else:
                filter.text += (line + "\n")
            return filter

        filter = Filter()
        filter.releaseVersion = self.version[2]
        # This isn't going to work right for Windows releases etc.
        filter.regexp = r"^(.*%d\.%d\.)\d+(.*)$" % self.version[0:2]
        filter.matchCount = 0
        filter.filter = filterFunction
        filter.text = ""

        if verbose: print "cd " + e.stage
        os.chdir(e.stage)

        for file in ['.message', 'README']:
            # initialize filter
            filter.matchCount = 0
            filter.text = ""
            localfile = "%s.%s" % (self.versionString,file)
            cmd = "ssh %s 'cat /ftp/pub/tux/xemacs/%s'" % (login,file)
            # cmd never changes anything, never dry run here.
            filter = execAndFilter(cmd,filter,dryRun=0,verbose=verbose)
            if filter.matchCount != 0:
                print "Warning: unexpected number of matches in README: %d" \
                      % (filter.matchCount)
            file = open(fn,"w")
            file.write(filter.text)
            file.close()
            print "XRE> Wrote " + fn + "."


    ## codename handling
    def getSeriesFromCodenameFilename (self, flags = {}):
        """We assume codename files live in etc/ and names are plural."""
        # flags not used

        return self.codenameFile[4:-1]

    def getCodenameFromFile (self, versionTuple, flags = {}):

        # flags not used

        if versionTuple is None:
            versionTuple = self.version
        versionString = "%d.%d.%d" % versionTuple

        file = open(self.codenameFile,"r")
        if file:
            # Sigh.  Steve is one-based ...
            if self.codenameFile == "../Codenames-21.2":
                lines = file.readlines()
                if len(lines) >= versionTuple[2]:
                    codename = strip(lines[versionTuple[2]-1])
            # ... and Martin is zero-based.
            elif self.codenameFile == "etc/VEGETABLES":
                lines = file.readlines()
                if len(lines) >= versionTuple[2]:
                    codename = strip(lines[versionTuple[2]])
            else:
                for line in file.readlines():
                    m = match(versionString + ":\s*(\S.*)$",line)
                    if m:
                        codename = strip(m.group(1))
            file.close()
        else:
            codename = None

        return codename


    ## version.sh handling

    def parseVersionFile (self, dryRun=0, verbose=0):
        """Parse version.sh into the versionDictionary member.

        The version file must start with shell magic (#!), otherwise an error
        is raised.  Empty lines and comments are ignored (and not entered in
        the dictionary).  Fields must be unique or an error is raised.

        Unknown fields are added to the versionRogueFields member."""

        self.versionDictionary = {}
        for field in self.versionStandardFields:
            self.versionDictionary[field] = None
        self.versionRogueFields = []

        os.chdir(self.engineer.stage + "/" + self.stem)
        file = open("version.sh")
        if not file: raise Error

        self.versionDictionary['shebang'] = strip(file.readline())
        for line in file.readlines():
            if match(r"^(\s*|\s*#.*)$", line): continue
            m = match(r"^([^=]+)=(.*)$", line)
            if not m: raise Error
            key = strip(m.group(1))
            value = strip(m.group(2))
            if self.versionDictionary.has_key(key):
                if self.versionDictionary[key] is None:
                    self.versionDictionary[key] = value
                else:
                    raise Error
            else:
                self.versionRogueFields.append(key)
                self.versionDictionary[key] = value
        file.close()


    # FIXME this isn't really "validation"
    def validateVersionDictionary (self, dryRun=0, verbose=0):
        """Validate the version dictionary.

        If the beta version is the previous value, update it.

        Requires that the version and codename members be initialized."""

        for key, value in self.versionDictionary.items():
            if key == 'shebang' and not match(r"^#!", value):
                raise Error
            elif key == 'emacs_is_beta' and not match(r"^t?$", value):
                self.warnings.append('strange emacs_is_beta value: ' + value)
            elif key == 'emacs_major_version':
                if self.version[0] == int(value):
                    pass
                elif self.version[2] == 0:
                    self.versionDictionary[key] = "%d" % self.version[0]
                else:
                    raise Error
            elif key == 'emacs_minor_version':
                if self.version[1] == int(value):
                    pass
                elif self.version[2] == 0:
                    self.versionDictionary[key] = "%d" % self.version[1]
                else:
                    raise Error
            elif key == 'emacs_beta_version':
                if self.version[2] == 0:
                    self.versionDictionary[key] = "%d" % self.version[2]
                    self.warnings.append('initial release of new version')
                elif self.version[2] - 1 == int(value):
                    self.versionDictionary[key] = "%d" % self.version[2]
                    self.warnings.append('bumped emacs_beta_version')
                elif self.version[2] == int(value):
                    self.warnings.append('version.sh is already finalized?')
                else:
                    raise Error
            elif key == 'xemacs_codename':
                codename_re = "['\"]?%s" % (self.codename, )
                # FIXME: should this be a re.search, instead?
                if not match(codename_re, value):
                    self.versionDictionary[key] = '"%s"' % (self.codename, )
                    self.warnings.append('codename updated to current')
            elif key == 'xemacs_extra_name':
                    self.versionDictionary[key] = '""'
            elif key == 'xemacs_release_date':
                    self.versionDictionary[key] = date.today().strftime('"%Y-%m-%d"')

        for field in self.versionStandardFields:
            if self.versionDictionary[field] is None:
                if field in self.versionRequiredFields:
                    raise Error
                else:
                    self.warnings.append('field %s missing from version.sh' \
                                         % field)

        if self.versionRogueFields:
            warning = 'unknown fields found in version.sh: '
            for field in self.versionRogueFields:
                warning += field + ", "
            self.warnings.append(warning[:-2])


    def writeVersionFile (self, dryRun=0, verbose=0):
        """Write version.sh based on the versionDictionary member."""

        old = abspath(self.engineer.stage + '/' + self.stem + "/" \
                      + self.project.versionFile)
        new = os.tempnam(dirname(old))
        file = open(new, 'w')
        if not file: raise Error

        for key in self.versionStandardFields:
            value = self.versionDictionary[key]
            if key == 'shebang':
                file.write("%s\n" % (value,))
            elif value is None:
                file.write("%s=\n" % (key,))
            else:
                file.write("%s=%s\n" % (key, value))

        for key in self.versionRogueFields:
            value = self.versionDictionary[key]
            file.write("%s=%s\n" % (key, value))

        file.close()

        os.unlink(old)
        os.rename(new,old)


    ## CHANGES file handling

    def parseChangesFile (self, dryRun=0, verbose=0):
        """Return a list of (type, section, platform, item, name) tuples.

        Only items up to the next version marker are returned.

        The raw CHANGES file basically consists of change items, which are
        full lines matching r'( *)-- (.*) -- (.*)' where the second group
        is the descriptive text, and the third group is the contributor
        name(s).

        The section is parsed from elsewhere.  Typical sections are UI,
        Lisp API, internals, doc, etc.

        The other defined kind of entry is a version marker, a full line
        matching r'to( XEmacs)? (\d+)\.(\d+)\.(\d+) "(.+)"'.

        Optionally, there may be prefatory material which continues up to
        the first change item or version marker, which is ignored.  Any
        other text not matching the defined entries will generate a
        warning or error."""

        # #### Maybe these variables should move to a config object?
        kindRE = r'(fix|update|new|improve)'
        sectionRE = r'(UI|Lisp API|internal|doc)'
        platformRE = r'(Unix|(native )?Windows|Cygwin|GTK|Motif|Qt)'
        itemRE = r'^-- '
        versionMarkerRE = r'to( XEmacs)? (\d+)\.(\d+)\.(\d+) "([^"]+)"'
        entryRE = "%s|%s" % (itemRE, versionMarkerRE)

        self.changesEntries = []
        versionMarkerFound = 0

        f = open(self.changesFile,"r")
        if not f:
            raise FileError, "No CHANGES file."
        
        line = f.readline ()
        m = match (entryRE, line)
        if not m and verbose:
            print "Found prefatory material.  Skipping...."
        while line:
            if match (entryRE, line):
                break
            if verbose > 1:
                print strip(line)
            line = f.readline ()

        m = match (versionMarkerRE, line)
        if m:
            if verbose:
                print "Found initial version marker."
            ver = (int(m.group(2)), int(m.group(3)), int(m.group(4)))
            codename  = m.group(5)
            if ver == self.version:
                if not match(codename, self.codename):
                    self.warnings.append("codename differs in %s" \
                                         % self.changesFile)
            else:
                raise ValueError, \
                      "%s not up to date (expected %s, found %s)" \
                                  % (self.changesFile, self.version, ver)
        line = f.readline()

        while line:
            m = match (itemRE, line)
            if m:
                line = strip (line)
                if verbose:
                    print "Found an item."
                while 1:
                    more = f.readline()
                    if more and match (r"\s+\S", more):
                        line += " " + strip (more)
                    else:
                        break
                developer = line
                descriptionEnd = 0
                while 1:
                    m = search (" -- ", developer)
                    if m:
                        descriptionEnd += m.start(0)
                        developer = developer[m.end(0):]
                    else:
                        break
                if descriptionEnd:
                    description = line[3:descriptionEnd]
                else:
                    self.warnings.append ("no developer in %s item:\n  %s" \
                                          % (self.changesFile, line))
                    developer = ""
                    description = line[3:]
                kind = search (kindRE, description)
                if kind:
                    kind = kind.group(0)
                else:
                    kind = ""
                section = search (sectionRE, description)
                if section:
                    section = section.group(0)
                else:
                    section = ""
                platform = search (platformRE, description)
                if platform:
                    platform = platform.group(0)
                else:
                    platform = ""
                self.changesEntries.append((kind, section, platform,
                                            description, developer))
                line = more
                continue
            m = match (versionMarkerRE, line)
            if m:
                if verbose:
                    print "Found terminating version marker."
                ver = (int(m.group(2)), int(m.group(3)), int(m.group(4)))
                if ver == self.previousVersion:
                    break
                else:
                    raise ValueError, "incorrect version marker in %s" \
                                      % self.changesFile
            elif not match (r"^\s*$", line):
                self.warnings.append ("unparsable line in %s:\n  %s" \
                                      % (self.changesFile, line))
            line = f.readline ()



    def sortChanges (self, dryRun=0, verbose=0):
        """Sort the list of recent CHANGES items in place."""

        Release.priorityMap = {
            None : 100,
            "fix" : 0,
            "update" : 1,
            "new" : 2,
            "UI" : 0,
            "Lisp API" : 2,
            "internal" : 3,
            "doc" : 1,
            "Unix" : 0,
            "Motif" : 1,
            "GTK" : 2,
            "Qt" : 3,
            "Windows" : 4,
            "native Windows" : 5,
            "Cygwin" : 6,
            }

        def compareChangeItems (a, b):
            """Compare two change items."""

            for i in range(0,4):
                if Release.priorityMap.has_key(a[i]):
                    aa = Release.priorityMap[a[i]]
                    bb = Release.priorityMap[b[i]]
                else:
                    aa = a[i]
                    bb = b[i]
                n = cmp(as, bb)
                if n: return n
            else:
                return 0
        self.changesEntries.sort(compareChangeItems)


    def changesToHTML (self, dryRun=0, verbose=0):
        """Return the recent CHANGES in HTML format as a string.

        Suitable for inserting in an HTML <body> element as content.

        Current implementation does not handle lists of related changes
        by a single developer."""

        html = """\
        <h1><a name="summary">Changes</a> in XEmacs %s "%s"</h1>
          <p>goto <a href="#announcement">announcement</a>, summary,
            <a href="#changes">changes</a></p>
          <ul>
"""            % (self.versionString, self.codename)

        for e in self.changesEntries:
            html += """\
          <li>
            %s (<em>%s</em>)
          </li>
"""            % (escape(e[3], htmlEscapeDictionary),
                  escape(e[4], htmlEscapeDictionary))

        return html + "    </ul>\n\n"


    def changesToText (self, dryRun=0, verbose=0):
        """Return the recent CHANGES in text format as a string.

        Suitable for inserting in a text announcement such as a mail
        message.

        Current implementation does not handle lists of related changes
        by a single developer."""

        text = '* Brief summary of Changes to XEmacs %s "%s"\n\n' \
               % (self.versionString, self.codename)

        for e in self.changesEntries:
            text += "-- %s -- %s\n" % (e[3], e[4])

        return text + "\n"


    ## ChangeLog handling

    def updateChangeLogs (self, herald=None, engineer=None, date=None, \
                          dryRun=-1, verbose=-1):
        """Update ChangeLogs.

        Finds all ChangeLogs under current directory, adds a log item
        containing the herald (string) by engineer (Developer object) on
        date (string in format YYYY-MM-DD).  Herald and engineer default
        to those of the current project, date defaults to today UTC."""
        if not herald:   herald = self.herald
        if not engineer: engineer = self.engineer
        if not date:     date = strftime("%Y-%m-%d",gmtime(time()))

        os.chdir(self.engineer.stage + "/" + self.stem)
        changelogs = self.findChangeLogs(".")

        for log in changelogs:
            self.fixupChangeLog(log,herald,date,engineer,0,1)


    def findChangeLogs(self, dir=None):
        """Return list of ChangeLogs relative to dir.

        DIR defaults to the top of the current checked-out tree."""

        if not dir: dir = self.engineer.stage + "/" + self.stem
        os.chdir(dir)

        def clean (string):
            if match ("./", string):
                string = string[2:]
            if string[-1] == "\n":
                string = string[:-1]
            return string

        return map(clean, os.popen("find . -name ChangeLog").readlines())


    def revertChangeLogs (self, herald=None, engineer=None, date=None, \
                          dryRun=-1, verbose=-1):
        """Revert ChangeLogs and version.sh to current CVS state.

        Finds all ChangeLogs under current directory."""

        # This function used to try to unmunge.  This is simpler and more
        # to the point.
        # FIXME: Use execAndTrace()?
        # FIXME: need to cd to stage
        # FIXME: check for CVS (not eg tarball)
        # FIXME: use an Access object
    
        targets = " ".join(["version.sh"] + self.findChangeLogs("."))
        os.system("rm -f " + targets)
        os.system("cvs update " + targets)


    def fixupChangeLog (self, log, herald=None, date=None, engineer=None,
                        dryRun=0, verbose=0):

        """Add herald to ChangeLog LOG if not present.

        Must be called in appropriate directory."""

        if not date:     date = strftime("%Y-%m-%d",gmtime(time()))
        if not herald:   herald = self.herald
        if not engineer: engineer = self.engineer

        infile = open(log, "r")
        contents = infile.read()
        infile.close

        #### FIXME definitions duplicated in abstractChangeLog
        logRE = r'\d\d\d\d-\d\d-\d\d  .*  <[^>]*>'
        heraldRE = r'XEmacs.* (\d+)\.(\d+)(\.|-beta)(\d+).*is released'
        releaseRE = compile(logRE + r'\n\n\t\* .*' \
                            + heraldRE + r'.*\n\n')

        m = search(releaseRE, contents)
        if not m:
            raise ValueError, "%s contains no herald" % log
        elif self.version == tuple(map(int, (m.group(1,2,4)))):
            if m.start == 0:
                self.warnings.append("%s already finalized" % log)
            else:
                self.warnings.append(log + " contains current herald" \
                                         + " preceded by cruft")
        else:
            old = abspath(log)
            new = os.tempnam(dirname(old))
            outfile = open(new, "w")
            if outfile:
                outfile.write("%s  %s  <%s@%s>\n\n\t* %s\n\n"
                              % (date,
                                 engineer.fullName,
                                 # This shows that Developer and Project
                                 # structures are incorrect.
                                 engineer.projectAlias,
                                 self.project.mailDomain,
                                 herald))
                outfile.write(contents)
                outfile.close()
                # FIXME: do some verification
                os.unlink(old)
                os.rename(new,old)
            else:
                raise IOError, "\nError: couldn't open new ChangeLog!"
        if verbose:
            print " done."


    def abstractChangeLog (self, log, dryRun=0, verbose=0):
        """Return recent entries from ChangeLog LOG for announcements."""

        logRE = r'\d\d\d\d-\d\d-\d\d  .*  <[^>]*>'
        heraldRE = r'XEmacs.* (\d+)\.(\d+)(\.|-beta)(\d+).*is released'
        releaseRE = compile(logRE + r'\n\n\t\* .*' \
                            + heraldRE + r'.*\n\n')

        f = open(log,"r")
        text = f.read()
        f.close()

        pos = 0
        m = releaseRE.match(text)
        if not m:
            self.warnings.append("%s doesn't start with herald" % log)
        elif self.version != tuple(map(int, (m.group(1,2,4)))):
            self.warnings.append("%s starts with old herald" % log)
            return ""
        else:
            pos = m.end(0)

        m = releaseRE.search(text, pos)
        if not m:
            raise Error, "%s contains no herald" % log
        elif self.previousVersion == tuple(map(int, (m.group(1,2,4)))):
            return text[0:m.start(0)]
        elif self.version == tuple(map(int, (m.group(1,2,4)))):
            self.warnings.append("%s contains cruft before current herald"
                                 % log)
            pos = m.end(0)
            m = releaseRE.search(text, pos)
            if not m:
                self.warnings.append("%s contains no earlier herald" % log)
                return text
            elif self.previousVersion == tuple(map(int, (m.group(1,2,4)))):
                self.warnings.append("%s missing current herald" % log)
                return text[0:m.start(0)]
            elif self.version == tuple(map(int, (m.group(1,2,4)))):
                raise Error, "%s contains leading cruft or duplicate herald" \
                             % log
            else:
                self.warnings.append("%s missing previous herald" % log)
                return text[0:m.start(0)]
        else:
            raise Error, "%s missing current and previous heralds" % log

        # #### for debugging
        raise Error, "shouldn't get here"


    def changeLogToHTML (self, changelog):
        """Format CHANGELOG's CONTENTS as HTML, returning a string.

        Suitable for inserting in an HTML <body> element as content.

        Current implementation simply adds an identifying header and wraps
        the text in a PRE element."""

        # HTML anchor name
        anchor = replace (changelog, "/", ":")

        contents = self.abstractChangeLog (changelog)

        template = """\
          <h2>ChangeLog Entries from <a name="%s">%s</a></h2>
          <p>goto <a href="#announcement">announcement</a>,
            <a href="#summary">summary</a>,
            <a href="#changes">changes</a></p>
          <pre xml:space="preserve">

"""
        html = template % (anchor, changelog)
        html += strip(escape(contents, htmlEscapeDictionary))
        return html + "</pre>\n\n"
        

    def changeLogToText (self, changelog):
        """Return the recent CHANGES in text format as a string.

        Suitable for inserting in a text announcement such as a mail
        message.

        Current implementation simply adds an identifying header."""

        # FIXME: this could be done only once
        contents = self.abstractChangeLog (changelog)

        return "-------- ChangeLog Entries from %s --------\n\n" % changelog \
               + strip(contents) + "\n\n"
        

    def writeAnnouncements (self):
        """Write #.#.#.content and #.#.#.announce files in the staging
        directory.

        Requires codename and herald to be previously generated."""

        map = {}
        if self.announceAddress:
            map['announceAddress'] = self.announceAddress
        else:
            map['announceAddress'] = 'xemacs-announce@xemacs.org'
        map['herald'] = self.herald[:-1]       # strip the period
        #### These probably have ...String versions.
        map['version'] = "%d.%d.%d" % self.version
        map['previousVersion'] = "%d.%d.%d" % self.previousVersion
        map['codename'] = self.codename
        map['previousCodename'] = self.getCodenameFromFile (self.previousVersion)
        map['series'] = self.getSeriesFromCodenameFilename ()
        if self.reliability:
            map['reliability'] = self.reliability
        else:
            map['reliability'] = 'beta'
        map['engineer'] = self.engineer.fullName
        map['role'] = self.engineer.comment
        map['alias'] = self.engineer.projectAlias
        map['domain'] = self.project.mailDomain
        #### This won't work for 21.4!
        map['releaseSpec'] = "-r r%d-%d-%d" % self.version
        map['currentSpec'] = "-r r%d-%d-current-beta" % self.version[:2]
        map['branchSpec'] = "-A"
        ordinals = [ 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', \
                     'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', \
                     'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', \
                     'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth', \
                     'twentieth', 'twenty-first', 'twenty-second',
                     'twenty-third', 'twenty-fourth', 'twenty-fifth',
                     'twenty-sixth', 'twenty-seventh', 'twenty-eighth',
                     'twenty-ninth', 'thirtieth' ]
        map['ordinal'] = ordinals[self.version[2]]

        # genpage wrapper
        # **** You probably should NOT replace these. ****
        if self.postamble is not None:
            postamble = self.postamble
        else:
            postamble = """</pre>\n\n"""
        if self.preamble is not None:
            preamble = self.preamble
        else:
            preamble = formatNamedVariables ("""\
%title%
%(herald)s
%author%
automatically generated (with release announcement) by xre.py
%main%
          <h1><a name="announcement">%(herald)s</a></h1>
          <p>goto announcement,
            <a href="#summary">summary</a>,
            <a href="#changes">changes</a></p>
          <pre xml:space="preserve">
""", map)

        # **** You usually shouldn't need to replace this. ****
        if self.header is not None:
            header = formatNamedVariables (self.header, map)
        else:
            header = formatNamedVariables ("""\
To: %(announceAddress)s
From: "%(engineer)s, %(role)s" &lt;%(alias)s@%(domain)s&gt;
Subject: %(herald)s.
Organization: The XEmacs Project
""", map)

        if self.intro is not None:
            intro = formatNamedVariables (self.intro, map)
        else:
            intro = formatNamedVariables ("""\
*          %(herald)s.
      "%(codename)s" is the %(ordinal)s in the %(series)s series.


The successor to XEmacs %(previousVersion)s "%(previousCodename)s",\
 "%(codename)s" adds """, map)

        if self.news is not None:
            news = formatNamedVariables (self.news, map)
        else:
            news = "<INSERT NEWS HERE>"

        if self.blurb is not None:
            blurb = formatNamedVariables (self.blurb, map)
        else:
            blurb = """\
The first release in this series, XEmacs 21.4.0 "Solid Vapor",
contained a large number of improvements and extensions to the current
stable version, XEmacs 21.1.14.  For more information about the
OXYMORON series, see etc/NEWS, the initial release announcement

	      http://www.xemacs.org/Releases/21.4.0.html

and the release planning page,

	     http://www.xemacs.org/Releases/Public-21.2/

For general information about XEmacs, the developers, and the user
community, see our home page,

		       http://www.xemacs.org/"""

        if self.disclaimer is not None:
            disclaimer = formatNamedVariables (self.disclaimer, map)
        else:
            disclaimer = formatNamedVariables ("""\
* XEmacs %(version)s is "%(reliability)s" software. 

The usual "no warranty" disclaimer (see etc/WARRANTY, sections 10 and
11) applies.  However, we are now experimenting with a level of
stability intermediate between "beta" and "stable", dubbed "gamma".
At this point all the developers and our beta testers trust the 21.4
code base with all their editing needs.  Many have found it
sufficiently stable that they've moved on to the development branch
again in search of some excitement.

After several months of testing, XEmacs %(version)s has been shown
sufficiently stable to be recommended to all users.  However, there
still remain a few outstanding problems that must be fixed before we
retire 21.1.""", map)

        if self.download is not None:
            download = formatNamedVariables (self.download, map)
        else:
            download = formatNamedVariables ("""\
* Availability

Anonymous ftp:

             ftp://ftp.xemacs.org/pub/xemacs/xemacs-21.4

See http://www.xemacs.org/Install/.  (Note that the tarball breakdown
is slightly different from that implied for 21.1.  For 21.4, the
xemacs-%(version)s.tar.gz tarball contains the full contents of the
xemacs-%(version)s-{src,elc,info}.tar.gz tarballs.)

If you already have a %(previousVersion)s source tree, a patchkit is available in
xemacs-%(previousVersion)s-%(version)s.patch.gz.  This does not update .elcs or .infos,
they will be rebuilt when you make XEmacs.  If you have an earlier
version, you can repeatedly apply patchkits.

Also, if you don't have the packages yet, see

        http://www.xemacs.org/Documentation/packageGuide.html.

Windows branch and installers:

The Windows branch continues to have a few changes not yet included in
the mainline.  It is preferred to the mainline for Windows users.

Anonymous (pserver) CVS:

Anonymous CVS is available.  We are very grateful to the staff at our
host, SunSITE.dk, for a lot of help and quick reponse to all our
requests.

If you haven't used XEmacs CVS recently, we moved the repository
before the 21.4.6 release.  The repository structure is the same as
before, so it should be possible to reuse an existing checked-out CVS
tree.

Take care that your Root is set correctly to

	 CVSROOT=:pserver:cvs@cvs.xemacs.org:/pack/xemacscvs

On platforms with a Bourne shell and find available, something like

      for r in `find . -name Root`; do echo $CVSROOT &gt; $r; done

will convert your entire tree.

Tags are also the same; to update to release %(version)s, use the release
tag "%(releaseSpec)s".  To update to the current release, use the flag
"%(currentSpec)s".  To update to the latest commits in CVS, use the flag
"%(branchSpec)s".

For more details, see

             http://www.xemacs.org/Develop/cvsaccess.html

Unique branch and release tags are assigned to the Windows branch.
See Andy Piper's announcements and release notes for details.""", map)

        post = header + "\n\n\n" + intro + news + "\n\n" + \
               blurb + "\n\n" + disclaimer + "\n\n" + download + "\n\n\n"
        html = preamble + post + postamble
        post = substituteHTMLEntities (post, HTMLEntityDictionary)

        self.parseChangesFile()         # FIXME: this should only be done once
        #self.sortChanges()
        html += self.changesToHTML()
        post += self.changesToText()

        # FIXME: this header should be generated
        # FIXME: ChangeLogs should be sorted
        html += """\
          <h1><a name="changes">ChangeLogs</a> for XEmacs %s "%s"</h1>
          <p>goto <a href="#announcement">announcement</a>,
            <a href="#summary">summary</a>,
            changes</p>
          <ul>
            <li>ChangeLog Entries from <a href="#ChangeLog">ChangeLog</a></li>
""" % (self.versionString, self.codename)
        v = self.version
        if v[0] > 21 or v[0] == 21 and (v[1] > 5 or v[1] == 5 and v[2] > 15):
            html += """\
            <li>ChangeLog Entries from <a href="#etc:ChangeLog">etc/ChangeLog</a></li>
"""
        html += """\
            <li>ChangeLog Entries from <a href="#lib-src:ChangeLog">lib-src/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#lisp:ChangeLog">lisp/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#lwlib:ChangeLog">lwlib/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#man:ChangeLog">man/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#netinstall:ChangeLog">netinstall/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#nt:ChangeLog">nt/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#src:ChangeLog">src/ChangeLog</a></li>
            <li>ChangeLog Entries from <a href="#tests:ChangeLog">tests/ChangeLog</a></li>
          </ul>\n\n"""

        for log in self.findChangeLogs ("."):
            html += self.changeLogToHTML (log)
        # FIXME: this header should be generated
        # FIXME: ChangeLogs should be sorted
        for log in self.findChangeLogs ("."):
            post += self.changeLogToText (log)

        html += """\
          <p>goto <a href="#announcement">announcement</a>,
            <a href="#summary">summary</a>,
            <a href="#changes">changes</a></p>

<!-- Keep this comment at the end of the file
Local variables:
mode: xml
sgml-omittag:nil
sgml-shorttag:nil
sgml-namecase-general:nil
sgml-general-insert-case:lower
sgml-minimize-attributes:nil
sgml-always-quote-attributes:t
sgml-indent-step:2
sgml-indent-data:t
sgml-parent-document:("../template.html" "html" "body" "table" "tr" "td")
sgml-exposed-tags:nil
sgml-local-catalogs:nil
sgml-local-ecat-files:nil
End:
-->
"""
        post += """-- 
Institute of Policy and Planning Sciences     http://turnbull.sk.tsukuba.ac.jp
University of Tsukuba                    Tennodai 1-1-1 Tsukuba 305-8573 JAPAN
               Ask not how you can "do" free software business;
              ask what your business can "do for" free software.
"""

        stage = self.engineer.stage
        f = open ("%s/%s.content" % (stage, self.versionString), "w")
        f.write (html)
        f.close()
        f = open ("%s/%s.announce" % (stage, self.versionString), "w")
        f.write (post)
        f.close()


### Where to get and update source code
class ServerURL:
    """Restricted form of Uniform Resource Locator.

    Parses a URL into components useful to various Web clients.
    The protocol, host, and basepath portions must be specified.
    (basepath may consist of only the root, '/'.)

    Initial attributes (arguments to constructor):
        url         the URL as a string

    Derived attributes:
        protocol    access method
        host        Internet (dotted quad or domain) address of server
        basepath    path to module
        user        ID for authorization
        password    authentication token
        port        UDP/TCP port to be used for network access
        tag         (correctly implemented?) tag portion of a URL (after \#)
        query       (correctly implemented?) query portion of a URL (after ?)
        remoteSpec  remote file spec for scp or rsync
        cvsroot     URL reformatted for use as value of cvs -d flag"""

    def __init__ (self, url):
        if url:
            self.url = url
            m = match ("^([-_A-Za-z0-9]+)://" + \
                       "(([-_A-Za-z0-9.]+)(:([-_A-Za-z0-9.]+))?@)?" + \
                       "([-_A-Za-z0-9.]+)(/[^\?\#]*)" + \
                       "(\#[^?]*)?(\?.*)?$", url)
            if m:
                self.protocol = m.group(1)
                self.user = m.group(3)
                self.password = m.group(5)
                self.host = m.group(6)
                self.basepath = m.group(7)
                self.tag = m.group(8)
                self.query = m.group(9)
                if self.user:
                    self.remoteSpec = self.user + "@"
                else:
                    self.remoteSpec = ""
                self.remoteSpec += self.host + ":" + self.basepath
                if self.protocol == "ext" or self.protocol == "pserver":
                    self.cvsroot = ":" + self.protocol + ":" + \
                                       self.remoteSpec
                else:
                    self.cvsroot = None
            else:
                print "Oops!  Couldn't parse URL:"
                print url
        else:
            self = None


# FIXME This class is probably obsoleted by the Access class.
class Server:
    """Data access server.

    The server may be a basic anonymous file server such as an FTP archive
    or a web server, or it may provide more sophisticated services such as
    CVS.  The server is denoted by a URL.  Besides several of the standard
    protocols used on the Web, several special protocols are available:

    ext      ext access for CVS
    pserver  pserver (usually anonymous) access for CVS
    ssh      SSH shell access
    scp      SSH remote copy
    rsync    peer-to-peer rsync
    rsyncd   rsync server (usually anonymous)

    Initial attributes (arguments to constructor):
        module     name of module
        shBaseURL  base URL (~ home directory) for shell access
        rwBaseURL  base URL for upload/commit operations
        roBaseURL  base URL for download/checkout operations

    Public methods:
        checkout
        commit
        tag

        In addition to the listed arguments, all of the methods accept the
        following options:
        clientOptions   sequence of options for client at startup
        commandOptions  sequence of options for client command
        verbose         debugging and information output
        dryRun          if non-nil, don't do dangerous/expensive operations"""

    def __init__ (self, module, \
                  shBaseURL=None, rwBaseURL=None, roBaseURL=None):
        """Construct a Server object.

        roBaseURL defaults to rwBaseURL if the latter is specified.  For
        write-only, specify roBaseURL as an empty string."""
        self.module = module
        if shBaseURL:
            self.shBaseURL = ServerURL(shBaseURL)
        else:
            self.shBaseURL = None
        if rwBaseURL:
            self.rwBaseURL = ServerURL(rwBaseURL)
        else:
            self.rwBaseURL = None
        if roBaseURL:
            self.roBaseURL = ServerURL(roBaseURL)
        elif self.rwBaseURL:
            self.roBaseURL = self.rwBaseURL
        else:
            self.roBaseURL = None

    def checkout (self, version, workspace, \
                  clientOptions=(), commandOptions=(), \
                  dryRun=0, verbose=2):
        """Checkout a source tree from a CVS repository.

        version         A tuple of version numbers.  A pair means a branch.
                        (0,0) is the trunk.  If a triple, a specific revision.
        workspace       path naming the top of the tree (checkout -d option)
                        The parent of workspace must exist.
        clientOptions   sequence of strings representing cvs options to
                        override any defaults; if the option takes an
                        argument, it is included in the string.
        commandOptions  sequence of strings representing checkout options
                        to override any defaults; if the option takes an
                        argument, it is included in the string.
        n.b. explicit version and workspace override options

        dryRun and verbose have execAndTrace (q.v.) semantics."""
        
        protocol = self.roBaseURL.protocol
        if protocol == "ext" or protocol == "pserver":
            self.cvsCheckout (version,workspace, \
                              clientOptions,commandOptions, \
                              dryRun,verbose)
        # probably generalizes to rcp, maybe to rsync
        elif protocol == "scp":
            self.scpCheckout (version,workspace, \
                              clientOptions,commandOptions, \
                              dryRun,verbose)
        elif protocol == "ftp" or protocol == "file":
            self.ftpCheckout (version,workspace, \
                              clientOptions,commandOptions, \
                              dryRun,verbose)
        else:
            return -1

        return 0

    def commit (self, files, comment, \
                clientOptions=(), commandOptions=(), \
                dryRun=0, verbose=2):
        """Commit a sequence of files to a branch.

        files may not be empty.
        Expects to be called with cwd in a workspace.

        comment   comment string (for the commit -m flag)
        cvsopts   options to override default CVS options
        cmopts    options to override default commit options

        dryRun and verbose have execAndTrace (q.v.) semantics."""

        protocol = self.rwBaseURL.protocol
        if protocol == "ext" or protocol == "pserver":
            self.cvsCommit (files,comment, \
                            clientOptions,commandOptions, \
                            dryRun,verbose)
        else:
            return -1

        return 0

    def tag (self, tag, target=None, files=['.'], \
             clientOptions=(), commandOptions=(), \
             dryRun=0, verbose=2):
        """Tag the repository.

        Expects to be called with cwd in a CVS workspace.

        tag             new tag
        target          if None, use cvs tag to tag at revisions in workspace
                        if present, it is an existing tag to evaluate for
                        revisions
        files           files to tag (if None, the rtag command is used)
        clientOptions   options to override default CVS options
        commandOptions  options to override default commit options
                        The -F option to move a tag is commonly used.

        dryRun and verbose have execAndTrace (q.v.) semantics."""

        protocol = self.rwBaseURL.protocol
        if protocol == "ext" or protocol == "pserver":
            self.cvsTag (tag, target, files, \
                         clientOptions, commandOptions, \
                         dryRun, verbose)
        else:
            return -1

        return 0

    ## CVS-specific functions
    def cvsCheckout (self, version, workspace, \
                     clientOptions=(), commandOptions=(), \
                     dryRun=0, verbose=2):
        """Checkout a source tree from a CVS repository.

        version         A tuple of version numbers.  A pair means a branch.
                        (0,0) is the trunk.  If a triple, a specific revision.
        workspace       path naming the top of the tree (checkout -d option)
                        The parent of workspace must exist.
        clientOptions   sequence of strings representing cvs options to
                        override any defaults; if the option takes an
                        argument, it is included in the string.
        commandOptions  sequence of strings representing checkout options
                        to override any defaults; if the option takes an
                        argument, it is included in the string.
        n.b. explicit version and workspace override options

        dryRun and verbose have execAndTrace (q.v.) semantics."""
        
        root = self.roBaseURL.cvsroot
        for opt in clientOptions:
            root += " " + opt

        workspace = " -d " + workspace
        for opt in list(commandOptions).reverse():
            workspace = " " + opt + workspace
        if version == (0,0):
            workspace += " -A"
        elif len(version) == 2:
            workspace += " -r release-%d-%d" % version
        elif len(version) == 3:
            workspace += " -r r%d-%d-%d" % version
        else:
            print "Version spec is weird."
            return -1

        cmd = "cvs -d %s checkout%s %s" % (root,workspace,self.module)
        updateCarefully(cmd,dryRun,verbose)

    def cvsCommit (self, files, comment, \
                   clientOptions=(), commandOptions=(), \
                   dryRun=0, verbose=2):
        """Commit a sequence of files to a branch.

        files may not be empty.
        Expects to be called with cwd in a CVS workspace.
        Normally does a recursive commit.

        comment   comment string (for the commit -m flag)
        cvsopts   options to override default CVS options
        cmopts    options to override default commit options

        dryRun and verbose have execAndTrace (q.v.) semantics."""

        root = self.rwBaseURL.cvsroot
        for opt in clientOptions:
            root += " " + opt

        args = ""
        for opt in commandOptions:
            args += " " + opt
        args += " -m '" + comment + "'"
        for file in files:
            args += " " + file

        # work around CVS recursive commit in current directory bug
        cmd = "cvs -d %s commit -l%s" % (root,args)
        commitCarefully(cmd)
        cmd = "cvs -d %s commit%s" % (root,args)
        commitCarefully(cmd,dryRun,verbose)

    def cvsTag (self, tag, target=None, files=None, \
                clientOptions=(), commandOptions=['-c','-F'], \
                dryRun=0, verbose=2):
        """Tag the repository.

        Expects to be called with cwd in a CVS workspace.

        tag             new tag
        target          if None, use cvs tag to tag at revisions in workspace
                        if present, it is an existing tag to evaluate for
                        revisions
        files           files to tag (if None, the rtag command is used)
        clientOptions   options to override default CVS options
        commandOptions  options to override default commit options
                        The -c option to check for uncommitted files and the
                        the -F option to move a tag are the default.

        dryRun and verbose have execAndTrace (q.v.) semantics."""

        root = self.rwBaseURL.cvsroot
        for opt in clientOptions:
            root += " " + opt

        args = ""
        for opt in commandOptions:
            args += " " + opt
        if target:
            args += " -r " + target
        args += " " + tag
        if files != None:
            operation = "tag"
            for file in files:
                args += " " + file
        else:
            operation = "rtag"

        cmd = "cvs -d %s %s%s" % (root,operation,args)
        execAndTrace(cmd,dryRun,verbose)


#### Utilities

htmlEscapeDictionary = { '&' : '&amp;', '<' : '&lt;', '>' : '&gt;', }

def escape (s, escapeDictionary):
    """Escape characters in S according to ESCAPEDICTIONARY."""

    s = list(s)
    for i in range(len(s)):
        if escapeDictionary.has_key(s[i]):
            s[i] = escapeDictionary[s[i]]
    return ''.join(s)
        

class Filter:
    """Implement filters.

    There are two predefined attributes: `code', which is the status of the
    filter, and `filter', which actually processes the stream.  Other
    attributes may be defined for the use of the `filter'."""
    def __init__ (self):
        self.code = 0
        self.filter = None


def updateCarefully (command, dryRun=0, verbose=2):
    """Repeatedly update (check out) the release until the tree is quiescent.

    Return a Filter object.

    Normally only two or three passes is necessary.  #### Fail ugly on
    inconsistent status. (means what?)

    `command' should be a CVS update or checkout command.  See execAndFilter
    for the use of `verbose' and `dryRun', and for the interpretation of the
    Filter object returned."""

    def updateCarefullyFilter (line, filter):
        #### Is this OK?  ACMR => commit needed, right?
        if match("[UP] ",line):
            filter.code = 1
        if match("[ACMR] ",line):
            filter.updateCarefullyInconsistencies.append(line)
            filter.code = 1
        return filter

    needUpdate = Filter()
    needUpdate.updateCarefullyInconsistencies = []
    needUpdate.code = 1
    needUpdate.filter = updateCarefullyFilter

    while needUpdate.code and not needUpdate.updateCarefullyInconsistencies:
        needUpdate.code = 0
        needUpdate = execAndFilter(command,needUpdate,dryRun,verbose)

    if needUpdate.updateCarefullyInconsistencies:
        print "The repository and the workspace are inconsistent:"
        for l in needUpdate.updateCarefullyInconsistencies:
            print l
        sys.exit(1)

def commitCarefully (command, dryRun=0, verbose=2):
    """Repeatedly commit the workspace until the tree is quiescent.

    Return a Filter object.

    Normally only two or three passes is necessary.  #### Fail ugly on
    inconsistent status. (means what?)

    `command' should be a CVS commit command.  See execAndFilter for the
    use of `verbose' and `dryRun', and for the interpretation of the
    Filter object returned."""

    def commitCarefullyFilter (line, filter):
        if match("Checking in ", line):
            filter.code = 1
            filter.commitCarefullyCommits.append(line)
        return filter

    needToCommit = Filter()
    needToCommit.code = 1
    needToCommit.commitCarefullyCommits = []
    needToCommit.filter = commitCarefullyFilter

    while needToCommit.code:
        needToCommit.code = 0
        needToCommit = execAndFilter(command,needToCommit,dryRun,verbose)


def execAndFilter (command, filter=None, dryRun=0, verbose=2):
    """Execute `command', filtering output with `filter'.filter.

    `filter''s filter is a function taking two arguments: the current
    line from `command''s output, and the current filter itself.  It
    is applied to each line of output from `command' in turn, and its
    return value is assigned to the current status.

    The default if `filter' is None is a Filter with filter = None.
    Effectively this just provides a status code.

    Normally display a trace to standard output.  The `verbose' flag
    determines the level of detail.  If positive, `command' is
    printed.  If verbose > 1, print output lines from the command.
    FIXME: should print filtered lines with verbose = 2, and raw
    output with verbose > 2.  If the `dryRun' parameter is positive,
    print but do not execute the command, regardless of the level of
    `verbose'.

    Return a Filter object.  The status code is in the `code' attribute.
    0 means normal execution and exit.  Negative statuses are errors.
    Positive values should not occur."""

    #
    if filter == None:
        filter = Filter()

    if dryRun > 0:
        print "DRYRUN> " + command
        return filter
    if verbose > 0:
        print "XRE> " + command
    f = os.popen(command)
    if not f:
        print "Error: pipe(" + command + ") failed."
        # not very graceful
        sys.exit (1)

    if type(filter) is InstanceType and filter.__class__ == Filter:
        while 1:
            l = f.readline()
            if l: l = strip(l)
            else: break
            if filter and filter.filter: filter = filter.filter(l,filter)
            if verbose > 1: print l

        pipestatus = f.close()
        if pipestatus:
            if pipestatus > 0:
                filter.code = -pipestatus
            else:
                # shouldn't happen?
                filter.code = pipestatus
        return filter
    else:
        raise TypeError, "the value of `filter' is not a Filter object."


def execAndTrace (command, dryRun=0, verbose=2):
    """Execute `command'.

    Normally displays a trace to standard output.  The `verbose' flag
    determines the level of detail.  If the `dryRun' parameter is set,
    print but do not execute the command.

    Return a Filter object.  The status code is in the `code' attribute.
    0 means normal execution and exit.  Negative statuses are errors.
    Positive values should not occur."""

    return execAndFilter (command,None,dryRun,verbose)


def printObject (objectName):
    print "Contents of", objectName
    for att in dir(eval(objectName)):
        print att, ':', eval(objectName + "." + att)


HTMLEntityDictionary = { '&gt;' : '>', '&lt;' : '<', '&amp;' : '&',
                         '&etago' : '</' }

def substituteHTMLEntities (string, map):
    """Substitute strings for HTML entities in STRING according to MAP.
    MAP is a dictionary with keys being entities (including the leading
    ampersand and trailing semicolon) and values being strings.
    #### Currently limited to ASCII values."""

    for (entity, subst) in map.iteritems():
        string = replace (string, entity, subst)
    return string


def formatNamedVariables (string, map):
    """Substitute strings for variable references in STRING according to MAP.
    MAP is a dictionary with keys being variable names (should be valid
    Python identifiers) and values arbitrary strings.  A variable reference
    looks like "%(identifier)s".
    #### There is no way to escape an apparent variable reference.
    #### If a replacement creates a variable reference, it may or may not
         be processed, depending on the order in which Python presents the
         items in MAP.
    #### Currently limited to ASCII values."""

    for (entity, subst) in map.iteritems():
        string = replace (string, "%("+entity+")s", subst)
    return string


#### data initialization
from xre_data import *

