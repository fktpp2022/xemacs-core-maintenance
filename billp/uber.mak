ifeq ($(XEMACS_SRC),)
XEMACS_SRC:=$(shell pwd)
endif

ifeq ($(wildcard $(XEMACS_SRC)/config.guess),)
$(error You must set the XEMACS_SRC variable if you are not running from the source tree)
endif

ARCH=$(shell $(XEMACS_SRC)/config.guess)
BASIC_MODES=debug release
BASIC_REDISPLAYS=gtk gnome x11 tty
BASIC_FLAVORS=mule nomule filecoding
EXOTIC_FLAVORS=union disunion
FREAKY_FLAVORS=pdump unexec

FLAVORS=$(foreach mode, $(BASIC_MODES), $(addprefix $(mode)/, $(foreach redisplay, $(BASIC_REDISPLAYS), $(addprefix $(redisplay)/, $(foreach basic, $(BASIC_FLAVORS), $(addprefix $(basic)/, $(foreach exotic, $(EXOTIC_FLAVORS), $(addprefix $(exotic)/, $(FREAKY_FLAVORS)))))))))

DIRS=$(addprefix $(ARCH)/,$(FLAVORS))
CONFIGS=$(DIRS:=/config.status)
BINARIES=$(DIRS:=/src/xemacs$(EXE))

SITE_PREFIXES=/usr/local

# The XEmacs 21.2 configure bitches and screams if a site-prefix does
# not exist.  This is lame, but...
ifneq ($(wildcard /opt/gnome/lib/libgtk*),)
SITE_PREFIXES:=$(SITE_PREFIXES):/opt/gnome
endif

# If we are using cygwin, then we want to add MSW instead of GTK
# to the list of configurations.
ifneq ($(findstring cygwin, $(ARCH)),)
BASIC_REDISPLAYS=msw x11 tty
EXE=.exe
endif

common_args=--site-prefixes=$(SITE_PREFIXES)
union_args=--use-union-type
disunion_args=--use-union-type=no
debug_args=--debug --error-checking=all --cflags="-g -pipe"
release_args=--error-checking=none --cflags="-O3 -pipe"
mule_args=--with-mule
nomule_args=--with-mule=no
filecoding_args=--with-mule=no --with-file-coding
tty_args=--with-gtk=no --with-gnome=no --with-x11=no --with-msw=no --with-tty
x11_args=--with-dragndrop
gtk_args=--with-gtk=yes --with-gnome=no --with-dragndrop
gnome_args=--with-gnome=yes --with-gtk=yes --with-dragndrop
msw_args=
pdump_args=--pdump
unexec_args=

ifeq ($(findstring solaris, $(ARCH)), solaris)
gtk_args=--with-gtk=yes --with-gnome=no --with-dragndrop
endif

.PHONY:

all: configs beta

configs: $(CONFIGS)

$(CONFIGS): $(XEMACS_SRC)/configure
	test -d $(@D) || mkdir -p $(@D)
	cd $(@D) && $(XEMACS_SRC)/configure $(common_args) $(foreach flag, $(addsuffix _args, $(subst /, , $(@D))), $($(flag)))

normal: $(BINARIES)

$(BINARIES):
	cd $(@D)/.. && $(MAKE) | tee -a xemacs-make-all.err 2>&1

beta: configs $(DIRS:=/src/xemacs$(EXE))

check: $(CONFIGS:=.check)

%.check:
	cd $(@D) && $(MAKE) check > xemacs-make-check.err 2>&1

# This will submit build reports for all successful compiles...
submit:
	$(XEMACS_SRC)/submit-build-reports.sh $(ARCH) $(XEMACS_SRC)

# These are tests for verifying the freaky voodoo above works.
test: $(CONFIGS:=.test)
	@for x in $(BINARIES); do echo $$x; done

%.test:
	@echo $(@:.test=): $(common_args) $(foreach flag, $(addsuffix _args, $(subst /, , $(@D))), $($(flag)))
