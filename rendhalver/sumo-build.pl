#!/usr/bin/perl
# sumo-build.pl

## Copyright (C) 2001, 2002 Rendhalver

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


# Commentary:

# This script if for building sumo packages
# it makes a sumo based on current packages

# Usage:
# sumo-build.pl

# now for the fun bits :)

use strict qw(vars);

# vars we will need
# ones you should change if needed
my $SumoBaseDir = "/home/rendhalver/Sumo/";
my $PackagesDir = "/ftp/pub/xemacs/packages/";

my @StdPackages = qw(Sun ada apel auctex bbdb build c-support calc calendar cc-mode 
		     clearcase cookie crisp debug dictionary dired docbookide ecb 
		     ecrypto edebug ediff edit-utils edt efs eieio elib emerge eshell 
		     ess eterm eudc footnote forms fortran-modes frame-icon fsf-compat 
		     games general-docs gnats gnus haskell-mode hm--html-menus ibuffer idlwave igrep 
		     ilisp ispell jde liece mail-lib mailcrypt mew mh-e mine misc-games 
		     mmm-mode net-utils ocaml os-utils pc pcl-cvs pcomplete perl-modes 
		     pgg prog-modes ps-print psgml psgml-dtds python-modes reftex rmail 
		     ruby-modes sasl scheme semantic sgml sh-script sieve slider sml-mode 
		     sounds-au sounds-wav speedbar strokes supercite texinfo text-modes textools 
		     time tm tooltalk tpu tramp vc vc-cc vhdl view-process viper vm w3 x-symbol 
		     xemacs-base xemacs-devel xslide xslt-process zenirc);

my @MulePackages = qw(edict egg-its latin-unity leim locale lookup mule-base mule-ucs skk);

my @DontInclude = qw(Sun general-docs x-symbol);

my $Debug = "0";

# ones you shouldn't change
my $Extract = "tar -xzf ";
if ($Debug) {
  $Extract = "tar -xvzf ";
}
my $MuleDir = "mule-packages/";
my $StdPkgDir = "xemacs-packages/";

# declared vars

# main code bits

opendir(PKGSDIR, $PackagesDir) or die "cant open directory\n";
my @PkgsDirList = readdir(PKGSDIR);

foreach my $File (@PkgsDirList) {
  my $PkgName;
  next if ($File =~ /^\./);
  next if ($File !~ /\-pkg\.tar\.gz$/);
  $File =~ /^([a-zA-Z0-9\-]*)\-\d{1}\.\d{2}\-pkg\.tar\.gz$/;
  $PkgName = $1;
  next if (! $PkgName);
  if ($Debug) {
    print "File    : ".$File."\n";
    print "PkgName : ".$PkgName."\n";
  }
  my @Result;
  @Result = grep /$PkgName/, @DontInclude;
  next if @Result;
  @Result = grep /$PkgName/, @MulePackages;
  if (@Result) {
    my $ExtractCommand = $Extract." ".$PackagesDir.$File;
    my $ExtractDir = $SumoBaseDir.$MuleDir;
    if ($Debug) {
      print "ExtractCommand : ".$ExtractCommand."\n";
      print "ExtractDir : ".$ExtractDir."\n";
    }
    print "extracting ".$File." to ".$SumoBaseDir.$MuleDir."\n";
    system("cd $ExtractDir && $ExtractCommand");
  }
  @Result = grep /$PkgName/, @StdPackages;
  if (@Result) {
    my $ExtractCommand = $Extract." ".$PackagesDir.$File;
    my $ExtractDir = $SumoBaseDir.$StdPkgDir;
    if ($Debug) {
      print "ExtractCommand : ".$ExtractCommand."\n";
      print "ExtractDir : ".$ExtractDir."\n";
    }
    print "extracting ".$File." to ".$SumoBaseDir.$StdPkgDir."\n";
    system("cd $ExtractDir && $ExtractCommand");
  }

}
#tar -cvIf xemacs-mule-sumo-`date +%Y-%m-%d`.tar.bz2 mule-packages/
# make sumo tar files
my $TarCommand;
my $gzipCommand = "tar -cz --owner=0 --group=0 -f ";
my $bzipCommand = "tar -cI --owner=0 --group=0 -f ";
my $DateCommand = `date +%Y-%m-%d`;
chomp $DateCommand;
# standard packages
# gzip version
$TarCommand = $gzipCommand."xemacs-sumo-".$DateCommand.".tar.gz xemacs-packages";
print "Standard gzip cmd : ".$TarCommand."\n";
system ($TarCommand);
# bzip version
$TarCommand = $bzipCommand."xemacs-sumo-".$DateCommand.".tar.bz2 xemacs-packages";
print "Standard bzip cmd : ".$TarCommand."\n";
system ($TarCommand);
# mule packages
# gzip version
$TarCommand = $gzipCommand."xemacs-mule-sumo-".$DateCommand.".tar.gz mule-packages";
print "Mule gzip cmd : ".$TarCommand."\n";
system ($TarCommand);
# bzip version
$TarCommand = $bzipCommand."xemacs-mule-sumo-".$DateCommand.".tar.bz2 mule-packages";
print "Mule bzip cmd : ".$TarCommand."\n";
system ($TarCommand);
exit ();
