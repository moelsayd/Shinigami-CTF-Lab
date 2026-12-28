#!/usr/bin/env bash
# v2 fix: git cannot store a nested .git directory, so cloning the repo (the
# documented install) always left this room broken - start.sh exited with
# ".git directory not found". The exposed repository is now created at start,
# with this install's flag inside it.
set -e
ROOM_DIR="$(cd "$(dirname "$0")" && pwd)"
GIT_DIR="$ROOM_DIR/target/.git"
mkdir -p "$GIT_DIR/refs/heads" "$GIT_DIR/objects"
cat > "$GIT_DIR/config" <<CONF
[core]
	repositoryformatversion = 0
	filemode = true
	bare = false
	logallrefupdates = true
[remote "origin"]
	url = git@internal.securecorp.lan:portal.git
	fetch = +refs/heads/*:refs/remotes/origin/*
# deploy note: staging token @@FLAG@@ - rotate before the next release
CONF
echo "ref: refs/heads/main" > "$GIT_DIR/HEAD"
echo "ref: refs/heads/main" > "$GIT_DIR/refs/heads/main"
cat > "$GIT_DIR/description" <<'DESC'
Unnamed repository; edit this file 'description' to name the repository.
DESC
