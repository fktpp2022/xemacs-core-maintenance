## global data initialization

from xre import Access, Developer, Project, Release
from copy import copy, deepcopy


xemacs = Project (
    fullName      = "XEmacs Project",
    alias         = "xemacs",
    mailDomain    = "xemacs.org",
    homePage      = "http://www.xemacs.org/",
    sourceSize    = 45,     # 21.5.8 is 65
    buildSize     = 40,     # guesstimate from 21.4.9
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
    comment         = "Release Manager, XEmacs 21.4",
    projectAlias    = "stephen",
    mailingAddress  = "turnbull@sk.tsukuba.ac.jp",
    stage           = "/playpen/Projects/XEmacs/staging",
    autoconf        = "autoconf2.13",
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
    #version = (21,5,4),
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
    #version = (21,4,10),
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


test = copy(candidate)
test.engineer = tester


windows = copy(gamma)
windows.cvsTag = "windows-21-4"
windows.changesFile = "CHANGES.msw"
windows.versionRequiredFields = (
    "shebang", "emacs_is_beta", "emacs_major_version", "emacs_minor_version",
    "emacs_beta_version", 'xemacs_codename', "emacs_kit_version"
    )
