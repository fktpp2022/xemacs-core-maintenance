## global data initialization

from xre import Access, Developer, Project, Release
from copy import copy


xemacs = Project (
    fullName      = "XEmacs Project",
    alias         = "xemacs",
    mailDomain    = "xemacs.org",
    homePage      = "http://www.xemacs.org/",
    sourceSize    = 30,     # from 21.4.5
    buildSize     = 80,
    uploadSize    = 20,
    versionFile   = "version.sh",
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
        path      = "/ftp/public/xemacs"
        ),
    upload = Access (
        scheme    = "scp",
        host      = "ftp.xemacs.org",
        path      = "/ftp/public/xemacs",
        direction = "upload"
        ),
    download = Access (
        scheme    = "scp",
        host      = "ftp.xemacs.org",
        path      = "/ftp/public/xemacs",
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
    comment         = "Release Manager, XEmacs 21.4",
    projectAlias    = "stephen",
    mailingAddress  = "turnbull@sk.tsukuba.ac.jp",
    stage           = "/var/tmp/XEmacs",
    autoconf        = "autoconf2.13",
    # Project resource accesses
    cvsRW           = Access (),        # defaults
    cvsRO           = Access (),        # defaults
    shell           = Access (user = "turnbull"),
    upload          = Access (user = "turnbull", direction = "upload"),
    download        = Access (user = "turnbull", direction = "download")
    )


tester = copy.copy (steve)
tester.fullName      = "Tester",
tester.comment       = "Test developer",
# Project resource accesses
tester.cvsRW.scheme  = "dummy"
tester.cvsRO         = Access (
           scheme    = "local",
           host      = None,
           path      = "/usr/local/cvsroot/XEmacs",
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
    version = (21,5,4),
    ancestorVersion = (21,2,47),
    codenameFile = "etc/VEGETABLES",
    project = xemacs,
    engineer = steve,
    cvsTag = "TRUNK",
#    copySource = "/home/steve/Projects/XEmacs/xemacs-21.5",
    # the order of the first few fields is built into M-x build-report
    versionStandardFields = (
        "shebang", "emacs_is_beta", "emacs_major_version",
        "emacs_minor_version", "emacs_beta_version", 'xemacs_codename',
        "emacs_kit_version", "infodock_major_version",
        "infodock_minor_version", "infodock_build_version"
        ),
    versionRequiredFields = (
        "shebang", "emacs_is_beta", "emacs_major_version",
        "emacs_minor_version", "emacs_beta_version", 'xemacs_codename'
        )
    )


gamma = Release(
    version = (21,4,9),
    ancestorVersion = (21,2,47),
    codenameFile = "etc/OXYMORONS",
    project = xemacs,
    cvsTag = "release-21-4",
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
        )
    )


candidate = copy(gamma)
candidate.isBeta = 1
# shouldn't need this
# candidate.changesFile = "CHANGES-release"
candidate.cvsTag = "candidate-21-4"
candidate.validate()


test = copy(candidate)
test.engineer = tester
test.validate()


windows = copy(gamma)
windows.cvsTag = "windows-21-4"
windows.changesFile = "CHANGES.msw"
windows.versionRequiredFields = (
    "shebang", "emacs_is_beta", "emacs_major_version", "emacs_minor_version",
    "emacs_beta_version", 'xemacs_codename', "emacs_kit_version"
    )
windows.validate()
