## global data initialization

from xre import Access, Developer, Project, Release
from copy import copy, deepcopy


xemacs = Project (
    fullName      = "XEmacs Project",
    alias         = "xemacs",
    mailDomain    = "xemacs.org",
    homePage      = "http://www.xemacs.org/",
    sourceSize    = 60,     # 21.5.16+CVS
    buildSize     = 60,     # guesstimate from 21.5.16+CVS
    uploadSize    = 20,     # 21.5.8 is 15
    versionFile   = "version.sh",
    # Always exclude Emacs backup files, the CVS, xemacs-packages, and mule-
    # packages subdirectories and files named ".precious", "TAGS", or
    # "MANIFEST". ("MANIFEST" is produced as a byproduct of makepatch.)
    excludeFiles  = { 'always'    : [ '*~', '.cvsignore', 'CVS', 'MANIFEST',
                                      '.precious', 'TAGS', 'xemacs-packages',
                                      'mule-packages' ],
                      # "display" is excluded as an artifact (space in file
                      # name in Wise) "TUTORIAL.*" are excluded because they
                      # are "binary"
                      'patch'     : [ '*.gz', 'display', 'TUTORIAL.ru',
                                      'TUTORIAL.th', '*.png', '*.bmp',
                                      '*.ico' ],
                      'generated' : [ '*.elc', '*.info*' ],
                      'tarball'   : [ ] },
    # Project resources accessible to developers
    cvsModule     = 'xemacs',
    cvsRW = Access (
        scheme    = "ext",    # requires ssh-agent
        host      = "cvs.xemacs.org",
        path      = "/pack/xemacscvs",
        user      = "xemacs"
        ),
    cvsRO = Access (
        scheme    = "pserver",
        host      = "cvs.xemacs.org",
        path      = "/pack/xemacscvs",
        user      = "cvs",
        password  = "cvs"
        ),
    shell = Access (
        scheme    = "ssh",
        host      = "ftp.xemacs.org",
        path      = "/ftp/pub/xemacs"
        ),
    upload = Access (
        scheme    = "scp",
        host      = "ftp.xemacs.org",
        path      = "/ftp/pub/xemacs",
        direction = "upload"
        ),
    download = Access (
        scheme    = "scp",
        host      = "ftp.xemacs.org",
        path      = "/ftp/pub/xemacs",
        direction = "download"
        )
    )


martin = Developer (
    fullName        = "Martin R. Buchholz",
    comment         = "Beta Release Engineer, XEmacs 21.2",
    projectAlias    = "martin",
    mailingAddress  = "mrb@m17n.org"
    # Project resource accesses
    )


steve = Developer (
    fullName        = "Stephen J. Turnbull",
    comment         = "XEmacs 21.5 Beta Engineer",
    projectAlias    = "stephen",
    mailingAddress  = "turnbull@sk.tsukuba.ac.jp",
    stage           = "/Users/steve/Software/XEmacs/staging",
    autoconf        = "autoconf",
    # Project resource accesses
    cvsRW           = Access (),        # defaults
    #cvsRO           = Access (),        # defaults
    cvsRO           = Access (          # sunsite pserver seems broken?
        scheme    = "ext",    # requires ssh-agent
        host      = "cvs.xemacs.org",
        path      = "/pack/xemacscvs",
        user      = "xemacs"
        ),
    shell           = Access (user = "turnbull"),
    upload          = Access (user = "turnbull", direction = "upload"),
    download        = Access (user = "turnbull", direction = "download")
    )
steve.validate()


tester = deepcopy (steve)
tester.fullName      = "Tester",
tester.comment       = "Test developer",
# Project resource accesses
tester.cvsRW.scheme  = "dummy"
tester.stage         = "/Users/steve/Software/XEmacs/staging"
tester.cvsRO         = Access (
           scheme    = "local",
           host      = None,
           path      = "/Users/steve/Software/Repositories/cvs.xemacs.org",
           user      = None
           )
tester.shell.scheme  = "dummy"
tester.upload.scheme = "dummy"
tester.validate()


#beta = Release(version = (21,2,47),
#               ancestorVersion = None,
#               codenameFile = "../Codenames-21.2",
#               project = xemacs,
#               engineer = steve,
#               isBeta = 0               # force 0 for prerelease
#               )


beta = Release(
    #version = (21,5,4),
    reliability = "beta",
    announceAddress = "xemacs-beta@xemacs.org",
    ancestorVersion = (21,2,47),
    codenameFile = "etc/VEGETABLES",
    project = xemacs,
    engineer = steve,
    tipCVSTag = None,
#    copySource = "/home/steve/Projects/XEmacs/xemacs-21.5",
    configureFlags = "--enable-sound=none" \
                     + " --with-ldap=no" \
                     + " --enable-mule" \
                     + " --enable-dialogs=athena" \
                     + " --enable-widgets=athena" \
                     + " --with-athena=xaw" \
                     + " --enable-pdump",
    # the order of the first few fields is built into M-x build-report
    versionStandardFields = (
        "shebang", "emacs_is_beta", "emacs_major_version",
        "emacs_minor_version", "emacs_beta_version", 'xemacs_codename',
        "emacs_kit_version", "infodock_major_version",
        "infodock_minor_version", "infodock_build_version",
        "xemacs_extra_name", "xemacs_release_date"
        ),
    versionRequiredFields = (
        "shebang", "emacs_is_beta", "emacs_major_version",
        "emacs_minor_version", "emacs_beta_version", 'xemacs_codename'
        ),
    intro = """\
*          %(herald)s.
      "%(codename)s" is the %(ordinal)s in the %(series)s series.


The successor to XEmacs %(previousVersion)s "%(previousCodename)s",\
 "%(codename)s" adds """,
    # news should be placed in a x.y.z.news file.
    blurb = """\
This is the development line.  The current series started with XEmacs 21.5.0
(an alias for XEmacs 21.4.0 "Solid Vapor", the first release in the current
stable line).  21.5 is the code base for introduction of major new subsystems
and fixes to design bugs that experience shows will introduce instability.
So far the main effort has been on improved support for Unicode, updates to
the build infrastructure, and development of new features in memory allocation.

For general information about XEmacs, the developers, and the user community,
see our home page,

		       http://www.xemacs.org/""",
    disclaimer = """\
* XEmacs %(version)s is "%(reliability)s" software. 

The usual "no warranty" disclaimer (see etc/WARRANTY, sections 10 and 11)
applies.  At this point in time, it is the version that most developers
are using for their daily work.  However, it is certain that many bugs
remain and new ones will be introduced as development proceeds.  Be sure
to take care to safe your work often and follow a regular backup regime.""",
    download = """\
* Availability

Anonymous ftp:

             ftp://ftp.xemacs.org/pub/xemacs/xemacs-21.5

See http://www.xemacs.org/Install/ for more information about building
from source.

If you already have a %(previousVersion)s source tree, a patchkit is available in
xemacs-%(previousVersion)s-%(version)s.patch.gz.  This does not update .elcs or .infos,
they will be rebuilt when you make XEmacs.  If you have an earlier
version, you can repeatedly apply patchkits.

Also, if you don't have the packages yet, see

        http://www.xemacs.org/Documentation/packageGuide.html.

Anonymous (pserver) CVS:

Anonymous CVS is available.  We are very grateful to the staff at our
host, SunSITE.dk, for a lot of help and quick reponse to all our
requests.

Take care that your Root is set correctly to

	 CVSROOT=:pserver:cvs@cvs.xemacs.org:/pack/xemacscvs

On platforms with a Bourne shell and find available, something like

      for r in `find . -name Root`; do echo $CVSROOT &gt; $r; done

will convert your entire tree.

To make it straightforward to access certain versions of the code, we have
a standard tagging policy.  To update to release %(version)s, use the update
flag "%(releaseSpec)s".  To update to the current release without referring to
it specifically, use the flag "%(currentSpec)s".  To update to the
latest commits in CVS, use the flag "%(branchSpec)s".  Then rebuild XEmacs.

For more details, see

             http://www.xemacs.org/Develop/cvsaccess.html ."""
    )


gamma = Release(
    #version = (21,4,10),
    ancestorVersion = (21,2,47),
    codenameFile = "etc/OXYMORONS",
    project = xemacs,
    tipCVSTag = "release-21-4",
#    copySource = "/home/steve/Projects/XEmacs/21.4-HEAD",
    engineer = steve,
    versionStandardFields = (
        "shebang", "emacs_is_beta", "emacs_major_version",
        "emacs_minor_version", "emacs_beta_version", 'xemacs_codename',
        "emacs_kit_version", "infodock_major_version",
        "infodock_minor_version", "infodock_build_version"
        ),
    versionRequiredFields = (
        "shebang", "emacs_is_beta", "emacs_major_version",
        "emacs_minor_version", "emacs_beta_version", 'xemacs_codename'
        ),
    configureFlags = "--with-sound=none" \
                     + " --with-ldap=no" \
                     + " --with-mule" \
                     + " --with-dialogs=athena" \
                     + " --with-widgets=athena" \
                     + " --with-athena=xaw" \
                     + " --pdump",
    )


candidate = copy(gamma)
candidate.isBeta = 1
# shouldn't need this
# candidate.changesFile = "CHANGES-release"
candidate.tipCVSTag = "candidate-21-4"


test = copy(beta)
test.engineer = tester


windows = copy(gamma)
windows.tipCVSTag = "windows-21-4"
windows.changesFile = "CHANGES.msw"
windows.versionRequiredFields = (
    "shebang", "emacs_is_beta", "emacs_major_version", "emacs_minor_version",
    "emacs_beta_version", 'xemacs_codename', "emacs_kit_version"
    )
