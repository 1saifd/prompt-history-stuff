# This file must be used with "source bin/activate.csh" *from csh*.
# You cannot run it directly.

# Created by Davide Di Blasi <davidedb@gmail.com>.
# Ported to Python 3.3 venv by Andrew Svetlov <andrew.svetlov@gmail.com>

alias deactivate 'test $?_OLD_VIRTUAL_PATH != 0 && setenv PATH "$_OLD_VIRTUAL_PATH" && unset _OLD_VIRTUAL_PATH; rehash; test $?_OLD_VIRTUAL_PROMPT != 0 && set prompt="$_OLD_VIRTUAL_PROMPT" && unset _OLD_VIRTUAL_PROMPT; unsetenv VIRTUAL_ENV; unsetenv VIRTUAL_ENV_PROMPT; test "\!:*" != "nondestructive" && unalias deactivate'

# Unset irrelevant variables.
deactivate nondestructive

<<<<<<< HEAD:poc/bin/activate.csh
setenv VIRTUAL_ENV "/Users/ryancyh/Desktop/coding/POC /Divercity-AWS/POC"
=======
setenv VIRTUAL_ENV /Users/danielribeiro/Documents/Divercity-AWS/poc_env
>>>>>>> 08bbd77 (aws databasse linked and some buttons added):poc_env/bin/activate.csh

set _OLD_VIRTUAL_PATH="$PATH"
setenv PATH "$VIRTUAL_ENV/"bin":$PATH"
setenv VIRTUAL_ENV_PROMPT poc_env


set _OLD_VIRTUAL_PROMPT="$prompt"

if (! "$?VIRTUAL_ENV_DISABLE_PROMPT") then
<<<<<<< HEAD:poc/bin/activate.csh
    set prompt = "(POC) $prompt"
    setenv VIRTUAL_ENV_PROMPT "(POC) "
=======
    set prompt = "("poc_env") $prompt:q"
>>>>>>> 08bbd77 (aws databasse linked and some buttons added):poc_env/bin/activate.csh
endif

alias pydoc python -m pydoc

rehash
