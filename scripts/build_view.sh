#!/bin/sh
# Source links preserve Lake's relative package layout while both packages build
# outside the submodule. All compiler writes go into the ignored build view.
set -eu
cd "$(dirname "$0")/.."
mkdir -p .build/formal .build/upstream/landfall/formal
link() {
    if [ ! -L "$2" ]; then ln -s "$1" "$2"; fi
    [ "$(readlink "$2")" = "$1" ]
}
for name in lean-toolchain lakefile.toml lake-manifest.json Widdershins Widdershins.lean Clients; do
    link "../../formal/$name" ".build/formal/$name"
done
for name in lean-toolchain lakefile.toml lake-manifest.json Arithmetic Arithmetic.lean; do
    link "../../../../upstream/landfall/formal/$name" ".build/upstream/landfall/formal/$name"
done
