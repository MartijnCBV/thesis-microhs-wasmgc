#!/bin/sh
set -e

exec mvn compile exec:java -Dexec.jvmArgs="-server -XX:+TieredCompilation -XX:+UseCompressedOops -Xms2g -Xmx2g"
