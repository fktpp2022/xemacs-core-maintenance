#### XEmacs Release Engineer module

# Copyright (C) 2001, 2002 Free Software Foundation

# Author: Stephen J. Turnbull <stephen@xemacs.org>
# Created: 2001-09-26
# Last-Modified: 2002-05-28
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
# M-x shell mode.  Then I do "from xre import gamma", followed by
# "gamma.doit()" which does most of what's necessary for a release.
# Note that by default doit() is pretty conservative about what does.
# You'll need to create a Developer object for yourself, and possibly
# one or more Server or Access objects.  The Project, Developer, and
# Release classes aren't very orthogonal, sorry!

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

### DONE
#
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
from string import split, strip
from time import strftime, gmtime, time
from re import compile, match, search, IGNORECASE
from os.path import dirname, isdir, abspath
from types import *
from copy import copy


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

        return "ssh %s@%s %s" % (self.user, self.host, cmd)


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
                  download = None):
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
        self.validate()

    def validate (self):
        """Check whether instance is ready for use.  If so, set valid true.

        If verbose, warn about incomplete or invalid entries.
        FIXME: currently does nothing."""
        self.valid = 1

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
        version                Tuple giving current version.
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
                               the home page, and FreshMeat."""

    def __init__ (self,
                  cvsTag,
                  version,
                  ancestorVersion,
                  codenameFile,
                  project,
                  engineer,
                  versionStandardFields,
                  versionRequiredFields,
                  isBeta = None,
                  changesFile = None,
                  branchPointTag = None
                  ):
        self.valid = 0
        self.state = None
        self.project = project
        self.engineer = engineer
        self.cvsTag = cvsTag
        self.version = version
        self.ancestorVersion = ancestorVersion    # redundant?
        if version[2]:
            self.previousVersion = version[0:2] + (version[2]-1,)
        else:
            self.previousVersion = ancestorVersion
        self.versionString = "%d.%d.%d" % version
        self.codenameFile = codenameFile
        self.stem = "%s-%d.%d.%d" % ((project.alias,) + self.version)
        self.previousStem = "%s-%d.%d.%d" \
                            % ((project.alias,) + self.previousVersion)
        self.versionDir = "%s-%d.%d" % ((project.alias,) + self.version[0:2])
        if isBeta != None:
            self.isBeta = isBeta
        else:
            self.isBeta = self.version[1] % 2
        if changesFile:
            self.changesFile = changesFile
        elif self.version[1] % 2:
            self.changesFile = "CHANGES-beta"
        else:
            self.changesFile = "CHANGES-release"
        self.branchPointTag = branchPointTag
        self.versionStandardFields = versionStandardFields
        self.versionRequiredFields = versionRequiredFields
        self.warnings = []
        self.validate()

    def doit (self, reallyCheckout=0, dontSign=0):
        """Automated release procedure.

        release is a Release object.  reallyCheckout is an integer:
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
        self.prepare(dryRun=reallyCheckout)
        self.finalize()
        self.abstract()
        self.package(dryRun=dontSign,verbose=2)
        self.check()
        print "The automated portion is done.  The rest is a dry run."
        self.tag()
        self.upload()
        self.makePublic()
        self.announce()
        print """Now apply methods
        tag(dryRun=0)
        upload(dryRun=0)
        makePublic(dryRun=0)
        announce(dryRun=0)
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

    def checkNoSpace (self, raiseOnInsufficient=0, dryRun=0, verbose=2):
        """Check whether space available is sufficient for building a release.

        Returns true if space insufficient, otherwise false.
        `raiseOnInsufficient' if true means raise an error condition rather
        than return.  If `verbose', print OK status.  `dryRun' is ignored."""

        vfsstat = os.statvfs(self.engineer.stage)
        avail = vfsstat[F_BAVAIL]/((1024*1024)/vfsstat[F_FRSIZE])
        # We need space for the full previous source tree, plus the current
        # source and generated files, plus the tarballs for upload.
        # Add 20% safety factor.
        # This is approximately correct for betas, which add 10MB for the
        # .elc and .info files, but lose 10MB of tarballs, too.
        # Currently ~156MB.
        p = self.project
        needs = 6*(p.sourceSize + p.buildSize + p.uploadSize)/5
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

    def prepare (self, dryRun=0, verbose=1):
        """Create clean source trees for current and previous release.

        Update to current state of relevant CVS branch, and verify
        consistency.

        dryRun is an integer with mostly execAndTrace (q.v.) semantics.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        # Initialize locals
        p = self.project
        e = self.engineer

        # CD to an appropriate staging area.  Check space and modes.
        if verbose: print "XRE> Preparing a source tree in " + e.stage
        os.chdir(e.stage)

        # 1. Remove existing trees and GPG signatures
        if verbose: print "XRE> 1. Remove existing trees and check space"
        execAndTrace("rm -rf " + self.previousStem)
        execAndTrace("rm -f *%d.%d.%d*.asc" % self.version)
        if dryRun == 0:
            execAndTrace("rm -rf " + self.stem)
            self.checkNoSpace(raiseOnInsufficient=1)
        else:
            self.checkNoSpace(raiseOnInsufficient=0)

        # 2. Checkout the current tip of the CVS branch.  (Theoretically
        #    we could reuse a work area, but this is safest.)
        access = copy(p.cvsRO)
        access.merge(e.cvsRO)
        access.query = "checkout"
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

    def finalize (self, dryRun=0, verbose=1):
        """Update configure, heralds in ChangeLogs, and version in version.sh.

        Do _not_ commit or tag here because that is externally visible."""
        
        if verbose:
            print "Updating configure:  ",
        # NB: cvs will not commit unless it's different (according to diff)
        os.chdir(self.engineer.stage + "/" + self.stem)
	execAndTrace(self.engineer.autoconf)
        if verbose:
            print "done."

        if verbose:
            print "Constructing herald:  ",
        self.getCodenameFromFile(dryRun, verbose)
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


    def abstract (self, dryRun=0, verbose=2):
        """Create documentation for release announcements.

        FIXME unimplemented or obsolete?"""

        pass


    def package (self, dryRun=0, verbose=2):
        """Create distribution ready for upload.

        Distribution includes patch, tarball(s), and PGP signatures.

        N.B. `dryRun' is _not_ a Boolean:  if > 1, do not make the patch
        and tarball(s).  If > 0 fake the signature files (to avoid
        repeated entry of the pass phrase), else sign gzip files with
        GnuPG (ASCII armored)."""

        if dryRun > 1 and verbose:
            print "Dry run, not making tarballs."
        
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

        # FIXME: excludes should be shared between makepatch and tar
        # "display" is excluded as an artifact (space in file name in Wise)
        # "TUTORIAL.*" are excluded because they are "binary"
        cmd = "makepatch --diff 'diff --text -u' --verbose" \
              + " --exclude '*.gz' --exclude display" \
              + " --exclude TUTORIAL.ru --exclude TUTORIAL.th" \
              + " --exclude '*.png' --exclude '*.bmp' --exclude '*.ico'" \
              + " --exclude '*.elc' --exclude '*.info*'" \
              + " --exclude MANIFEST --exclude .precious " \
              + oldspace + " " + newspace + " > " + patchkit
        execAndTrace(cmd, dryRun, verbose)
        execAndTrace("gzip --best --force " + patchkit, dryRun, verbose)

        # 3.  Make tarballs.
        self.makeTarballs(self.stem,self.isBeta,dryRun,verbose)

        # 4.  PGP sign tarball(s) and patch.
        # Unfortunately, it doesn't seem possible to batch this.
        if dryRun == 0:
            cmd = 'for i in *' + self.versionString + \
                  '*.gz; do gpg --armor --detach-sign $i; done'
        else:
            cmd = 'for i in *' + self.versionString + \
                  '*.gz; do echo "Faked signature" >$i.asc; done'
        execAndTrace(cmd, dryRun, verbose)


    def check (self, dryRun=-1, verbose=-1):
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


    def tag (self, dryRun=1, verbose=2):
        """Commit and tag the CVS repository.

        NB: Expects to find a fresh branch already made for a .0 release.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        p = self.project
        e = self.engineer
        tag = copy(p.cvsRW)
        tag.merge(e.cvsRW)
        tag.query = "tag"
        releaseTag = "r%d-%d-%d" % self.version

        rtag = copy(tag)
        rtag.fragment = releaseTag
        rtag.query = "rtag -F"
        movingTag = "r%d-%d-current-beta" % self.version[:2]

        commit = copy(tag)
        commit.query = "commit -m'%s'" % (self.herald,)

        if dryRun:                           # not ready for prime time
            print "Dry run, not executing commit and tag operations."
            self.warnings.append("""\
Commit changed files (should only be ChangeLogs and version.sh, maybe
CHANGES-beta or CHANGES-release, maybe configure) and tag Repository:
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

Run the beta version of this function with `release.tag(dryRun=0)'.
""" \
            % (commit.cvs(target="file"),
               tag.cvs(target=releaseTag),
               rtag.cvs(target=movingTag,module=p.cvsModule)))
        else:
            os.chdir(e.stage + "/" + self.stem)
        
            changedFiles = [ "version.sh", "configure" ]
            changedFiles += self.findChangeLogs(".")
            # FIXME the interface here should be
            # execAndFilter(commit.cvs(),commitCarefullyFilter)
            # similarly for updateCarefully()
            for file in changeFiles:
                commitCarefully(commit.cvs(target=file))

            tag = "%s-%d" % (stem,self.version[2])
            execAndTrace(tag.cvs(target=releaseTag))
            if self.isBeta:
                execAndTrace(rtag.cvs(target=movingTag,module=p.cvsModule))


    def upload (self, dryRun=1, verbose=2):
        """Upload distribution to primary distribution host.

        Distribution includes tarball(s), patch, and PGP signatures.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here."""

        if dryRun:                      # not ready for prime time
            print """Dry run: not executing uploads.

Run the beta version of this function with `release.upload(dryRun=0)'."""

        # Procedure:
        # 0. generic config
        e = self.engineer
        os.chdir(e.stage)

        shell = copy(self.project.shell)
        shell.merge(e.shell)
        upload = copy(self.project.upload)
        shell.merge(e.upload)

        # Upload FTP READMEs for public releases.
        for filename in ['.message','README']:
            cmd = upload.scp(source=self.versionString+filename,
                             target=filename)
            execAndTrace(cmd, dryRun, verbose)

        # Upload distribution
        if self.isBeta:
            # Adrian (it looks like) changed this
            #distdir = "%s/beta/%s" % (upload.path, self.versionDir)
            distdir = "%s/beta" % upload.path
            tmpdir = distdir + "/tmp"
        else:
            distdir = "%s/%s" % (upload.path, self.versionDir)
            tmpdir = distdir + "/pretest"
        upload.path = tmpdir

        latest = "LATEST.IS." + self.versionString + " " \
                 + "LATEST-IS-" + self.versionString + " "
        patchkit = self.previousStem + "-" + self.versionString + ".patch.gz"

        # 1. Construct list of uploads: tarball(s), patch, .sigs.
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
        # don't forget patchkit here
        uploads = tarballs + " " + patchkit + " " + pgpFiles
        pgpFiles = pgpFiles[1:]

        # paranoia re premature access
        for f in uploadlist:
            if verbose > 0: print "chmod 0600 " + f
            os.chmod(f,0600)

        for cmd in [
            shell.run("mkdir -p " + tmpdir),
            shell.run("'cd %s && rm -f %s'" % (tmpdir,uploads)),
            upload.scp(source=uploads,target=tmpdir),
            shell.run("'cd %s && rm -f %s'" % (distdir,uploads))
            ]:
            execAndTrace(cmd, dryRun, verbose)


    def makePublic (self, dryRun=2, verbose=2):
        """Maybe move distribution to public directory,and timestamp.

        Distribution includes tarball(s), patch, and PGP signatures.

        `dryRun'==0 means stamp and move.  `dryRun'==1 means stamp only.
        `dryRun'==2 means do nothing.

        This function normally requires access to the Internet.
        Do not initialize, set, or update any global variables here.

        FIXME: this overload of dryRun is too tricky."""

        # abbreviations
        e = self.engineer
        s = self.project.upload
        login = e.uploadAuthUser + "@" + s.host
        patchkit = self.previousStem + "-" + self.versionString + ".patch.gz"
        # on upload host
        if self.isBeta:
            # Adrian (it looks like) changed this
            #distdir = "%s/beta/%s/" % (s.basepath,self.versionDir)
            distdir = "%s/beta/" % (s.basepath)
            tmpdir = distdir + "tmp/"
        else:
            distdir = "%s/%s/" % (s.basepath,self.versionDir)
            tmpdir = distdir + "pretest/"
        latest = "LATEST.IS." + self.versionString + " " \
                 + "LATEST-IS-" + self.versionString + " "

        os.chdir(e.stage)

        # 1. Construct list of uploads: tarball(s), patch, .sigs.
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
        uploads = tarballs + " " + patchkit + " " + pgpFiles

        cmd = "ssh %s 'cd %s && chmod 0600 %s && mv %s %s'" \
              % (login,tmpdir,uploads,uploads,distdir)
        execAndTrace(cmd, dryRun, verbose)

        # 7. Timestamps in the right order...
        # Um, Martin, why is this right?
        # build up a remote command
        if dryRun == 1:
            remotecmd = "cd " + tmpdir
        else:
            remotecmd =   "cd " + distdir \
                        + " && rm -f LATEST?IS*" \
                        + " && touch " + latest + " && sleep 1"
        remotecmd +=   " && touch " + pgpFiles + " && sleep 1" \
                     + " && touch " + patchkit + " && sleep 1" \
                     + " && touch " + tarballs + " && sleep 1" \
                     + " && chmod 444 " + uploads
        if dryRun != 1:
            remotecmd += " " + latest
        # quote for the local shell and execute it
        if dryRun > 0:
            dryRun -= 1
        cmd = "ssh %s '%s'" % (login,remotecmd)
        execAndTrace(cmd, dryRun, verbose)


    def announce (self, dryRun=1, verbose=-1):
        """Post announcements.

        Relevant channels include xemacs-announce, the home page, and
        FreshMeat.

        This function may require access to the Internet.
        Do not initialize, set, or update any global variables here."""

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
            os.chdir(self.e.stage)
            print \
"""You must execute release.announce() by hand.
Post the announcement to the home pages (Martin has this automated, how?),
./index.content, ./Releases/index.content, and ./Releases/$VERSION.content.
Update /pub/xemacs/{.message,README} on FTP site by ssh and sed.  Or see
updateFtpREADMEs and updateFtpMessage below.
Post Release Manager Activity Report to xemacs-beta.
Post to xemacs-beta (for betas and prereleases) and to xemacs-announce
(for public releases).  Also notify FreshMeat for public releases."""

    ### Private methods

    # This is very XEmacs-specific and probably should be moved out of here.
    def makeTarballs (self, dir, fullOnly=0, dryRun=-1, verbose=2):
        """Make distribution tarballs for XEmacs.

        Always exclude the CVS, xemacs-packages, and mule-packages
        subdirectories and files named ".precious", "TAGS", or "MANIFEST".
        ("MANIFEST" is produced as a byproduct of makepatch.)
        Always make the full source + compiled Lisp + Info tarball.
        If fullOnly is false, also make the disaggregated source-only,
        elc, and info tarballs.

        Assumes cwd is the staging directory."""

        if not isdir(dir):
            raise TypeError, dir + " is not a directory."

        def makeTarball (tarball, arguments, verbose = 1):
            if os.access(tarball,os.F_OK):
                os.unlink(tarball)
            cmd = "tar --create --file " + tarball + arguments
            execAndTrace(cmd)
            if os.access(tarball+".gz",os.F_OK):
                os.unlink(tarball+".gz")
            execAndTrace("gzip --best --force " + tarball)

        excludeAlways  = " --exclude CVS --exclude .precious --exclude TAGS" \
                         + " --exclude MANIFEST --exclude xemacs-packages" \
                         + " --exclude mule-packages"
        excludeGenerated = " --exclude '*.info*' --exclude '*.elc'"

        if not fullOnly:
            # make src tarball first
            tarball = dir + "-src.tar"
            targets = " " + dir
            makeTarball(tarball,excludeAlways+excludeGenerated+targets)

        # build and clean leaving .elcs and .infos
        # FIXME: *must* check error returns!!
        testXEmacsAuto = " && make check"
        testXEmacsOnX = " && LC_ALL=C src/xemacs -vanilla" \
                           + " -eval '(sleep-for 2)' -kill"
        ret = execAndTrace("cd %s" % dir \
                           + " && ./configure --with-mule && make" \
                           + testXEmacsAuto \
                           + testXEmacsOnX \
                           + " && make distclean")
        if ret.code:
            self.warnings.append("Error return (%d) from build!" % (ret.code))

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
        s = self.project.ftpServer.rwBaseURL
        login = e.uploadAuthUser + "@" + s.host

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

    def getCodenameFromFile (self, dryRun=0, verbose=0):

        file = open(self.codenameFile,"r")
        if file:
            # Sigh.  Steve is one-based ...
            if self.codenameFile == "../Codenames-21.2":
                lines = file.readlines()
                if len(lines) >= self.version[2]:
                    self.codename = strip(lines[self.version[2]-1])
            # ... and Martin is zero-based.
            elif self.codenameFile == "etc/VEGETABLES":
                lines = file.readlines()
                if len(lines) >= self.version[2]:
                    self.codename = strip(lines[self.version[2]])
            else:
                for line in file.readlines():
                    m = match(self.versionString + ":\s*(\S.*)$",line)
                    if m:
                        self.codename = strip(m.group(1))
            file.close()
        else:
            self.codename = None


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

        self.versionDictionary['shebang'] = file.readline()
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
                if not match(self.codename, value):
                    self.versionDictionary[key] = self.codename
                    self.warnings.append('codename upated to current')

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
        name(s).  Note that the second group should not contain an
        instance of ' -- ', but this is not enforced.

        The section is parsed from elsewhere.  Typical sections are UI,
        Lisp API, internals, doc, etc.

        The other defined kind of entry is a version marker, a full line
        matching r'to( XEmacs)? (\d+)\.(\d+)\.(\d+) "(.+)"'.

        Optionally, there may be prefatory material which continues up to
        the first change item or version marker, which is ignored.  Any
        other text not matching the defined entries will generate a
        warning or error."""

        # #### Maybe these variables should move to a config object?
        kindRE = r'(fix|update|new)'
        sectionRE = r'(UI|Lisp API|internal|doc)'
        platformRE = r'(Unix|(native )?Windows|Cygwin|GTK|Motif)'
        itemRE = r'( *)-- (.*) -- (.*)'
        versionMarkerRE = r'to( XEmacs)? (\d+)\.(\d+)\.(\d+) "(.+)"'
        entryRE = "^([ \t]*|%s|%s)$" % (itemRE, versionMarkerRE)

        self.changesEntries = []
        versionMarkerFound = 0

        f = open(self.changesFile,"r")
        if not f:
            raise Error, "No CHANGES file."
        
        line = f.readline ()
        m = match (entryRE, line)
        if not m and verbose:
            print "Found prefatory material.  Skipping...."
        while line:
            if match (entryRE, line):
                break
            line = f.readline ()

        while line:
            m = match (entryRE, line)
            if m and m.group(3):
                description = m.group(3)
                developer = m.group(4)
                kind = match (kindRE, description)
                if kind:
                    kind = kind.group(0)
                section = match (sectionRE, description)
                if section:
                    section = section.group(0)
                platform = match (platformRE, description)
                if platform:
                    platform = platform.group(0)
                self.changesEntries.append((kind, section, platform,
                                            description, developer))
            elif m and m.group(6):
                ver = (int(m.group(6)), int(m.group(7)), int(m.group(8)))
                vcode  = m.group(9)
                if ver == self.version:
                    if not match(codename, self.codename):
                        self.warnings.append("codename differs in %s" \
                                             % self.changesFile)
                    versionMarkerFound = 1
                elif ver == self.previousVersion:
                    break
                else:
                    raise Error, "%s not up to date, workspace OK?" \
                                 % self.changesFile
            line = f.readline ()
        if not versionMarkerFound:
            self.warnings.append("%s missing current version marker" \
                                 % self.changesFile)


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

        html = """
    <h2>Brief summary of Changes to XEmacs %s "%s"</h2>

    <ul>
"""            % (self.versionString, self.codename)

        for e in self.changesEntries:
            html += "      <li>\n        %s (<em>%s</em>)\n      </li>\n" \
                    % (escape(e[3], htmlEscapeDictionary),
                       escape(e[4], htmlEscapeDictionary))

        return html + "    </ul>\n"


    def changesToText (self, dryRun=0, verbose=0):
        """Return the recent CHANGES in text format as a string.

        Suitable for inserting in a text announcement such as a mail
        message.

        Current implementation does not handle lists of related changes
        by a single developer."""

        text = """
* Brief summary of Changes to XEmacs %s "%s"

"""            % (self.versionString, self.codename)

        for e in self.changesEntries:
            text += "-- %s -- %s\n" % (e[3], e[4])

        return text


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

        # cheesy way to strip newlines and remove ./ prefix from find
        def clean (string):
            return string[2:-1]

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


    def changeLogToHTML (changelog, contents):
        """Format CHANGELOG's CONTENTS as HTML, returning a string.

        Suitable for inserting in an HTML <body> element as content.

        Current implementation simply adds an identifying header and wraps
        the text in a PRE element."""

        #### FIXME fixup for Adrian's format
        html = "\    <h3>Entries from %s</h3>\n\n      <pre>" \
               % escape(changelog, htmlEscapeDictionary)
        html += escape(contents, htmlEscapeDictionary)
        return html + "</pre>\n"
        

    def changeLogToText (changelog, contents):
        """Return the recent CHANGES in text format as a string.

        Suitable for inserting in a text announcement such as a mail
        message.

        Current implementation simply adds an identifying header."""

        #### FIXME fixup for Adrian's format
        return "-------- ChangeLog entries from %s --------\n\n" % changelog \
               + contents
        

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
    for i in len(s):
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


#### data initialization
from xre_data import *

