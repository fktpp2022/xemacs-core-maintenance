#!/usr/bin/perl -w
# Script to automatize the uploading of a binary xemacs-package.
# Written by Andreas Jaeger <aj@suse.de>, 2000.


use File::Basename;

use vars qw($cvs_command $package $version $package_path $upload_command);
use vars qw($upload_final_params $tag);

use vars qw($config_suse $upload_package_index);


# Start of configuration:
$upload_package_index = 1;
$config_suse = 0;
$cvs_command = 'cvs -d :ext:xemacs@cvs.xemacs.org:/pack/xemacscvs';
if ($config_suse) {
  $package_path = "/usr/local/aj/staging/";
} else {
  $package_path = "/tmp/packages-staging/";
}
# The upload command line is:
# "$upload_command files $upload_final_params"
# Supply some suitable parameter:
$upload_command = "scp ";
$upload_final_params = 'mrb@ftp.xemacs.org:';
# End of configuration


$ENV{"CVS_RSH"} = 'ssh';

$package = basename (`pwd`);
print "Package: $package\n";
$version = &inc_version ();

# Sometimes autoloads is not generated correctly - force to
# rebuild it from scratch.
unlink ("auto-autoloads.el", "auto-autoloads.elc");
system ("make bindist") == 0
  or die ("make bindist failed: $!");
print "Commiting make file...\n";
system ("$cvs_command commit -m \"Incremented version number to $version.\" Makefile")
  == 0
  or die ("cvs commit failed: $!");
$tag = "$package-$version";
$tag =~ s/\./_/;
print "Running cvs tag $tag...\n";
system ("$cvs_command tag $tag") == 0
  or die ("cvs tag failed: $?");

&upload_files;

sub inc_version {
  my ($major, $minor);

  open MAKEFILE, "<Makefile"
    or die ("Can't open Makefile: $!");

  open MAKEFILE_TMP, ">Makefile.tmp.$$"
    or die ("Can't open Makefile.tmp.$$: $!");

  while (<MAKEFILE>) {
    if (/^VERSION = (\d+)\.(\d+)/) {
      $major = $1;
      $minor = $2;
      print "Old Version: $major.$minor\n";
      ++$minor;
      print MAKEFILE_TMP "VERSION = $major.$minor\n";
      print "New Version: $major.$minor\n";
      next;
    }
    print MAKEFILE_TMP $_;
  }
  close MAKEFILE
    or die "Closing Makefile: $!";
  close MAKEFILE_TMP
    or die "Closing Makefile.tmp.$$: $!";

  if (!defined $major) {
    unlink "Makefile.tmp.$$";
    die ("No version number found");
  }
  unlink "Makefile"
    or die "Can't unlink Makefile: $!";
  rename "Makefile.tmp.$$", "Makefile"
    or die "Can't move Makefile.tmp.$$ to Makefile: $!";

  return "$major.$minor";
}

sub upload_files {
  my ($files);

  print "Uploading files...\n";


  $files = "${package_path}$package-$version-pkg.tar.gz";
  $files .= " ${package_path}package-index" if $upload_package_index;

  $command = "$upload_command $files $upload_final_params";
  system ("ls -l $files");
  print "Command: $command\n";
  system ($command) == 0
    or die ("Couldn't upload files: $!");
}
