#!/bin/sh

# $Id$

oldpidfile=$HOME/.xemacs_smoketest_pid

newpid=`pgrep -u matsl xemacs-21`
if [ $? -ne 0 ] 
then
    echo "no process" > $oldpidfile
    # echo "`date`: No process."
    exit
fi

oldpid=`cat $oldpidfile`

if [ "$oldpid" == "$newpid" ]
then
    echo "`date`: Same process ($oldpid). Try to kill it"
    kill $oldpid
    echo "no process" > $oldpidfile
else
    echo "`date`: New process ($newpid). Continue."
    echo $newpid > $oldpidfile
fi
