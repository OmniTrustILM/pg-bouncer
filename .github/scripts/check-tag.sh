#!/usr/bin/env bash
# Checks, before anything is published, that a release tag can publish the image and the chart.
# Usage: check-tag.sh <image>, with the tag in GITHUB_REF_NAME and its commit checked out.
set -euo pipefail

image="hub.omnitrustregistry.com/ilm/$1"
tag="$GITHUB_REF_NAME"
charts=(deploy/charts/*)

fail() {
  echo "::error::$1" >&2
  exit 1
}

git merge-base --is-ancestor HEAD origin/main \
  || fail "The commit of the tag '$tag' must be merged to main"

version=$(yq .version "${charts[0]}/Chart.yaml")
app_version=$(yq .appVersion "${charts[0]}/Chart.yaml")
image_tag=$(yq .image.tag "${charts[0]}/values.yaml")
image_digest=$(yq '.image.digest // ""' "${charts[0]}/values.yaml")
base_version=$(sed -n 's/^FROM [^:]*:v\{0,1\}//p' Dockerfile)

[[ "$tag" == "$version" && "$tag" == "$image_tag" ]] \
  || fail "Tag '$tag' must equal the chart version '$version' and the image tag '$image_tag'"
[[ -z "$image_digest" ]] \
  || fail "The image digest must be empty, because the chart uses it instead of the image tag"
[[ "$app_version" == "$base_version" ]] \
  || fail "The appVersion '$app_version' must equal the version '$base_version' of the base image"
[[ "$app_version" =~ ^[0-9]+\.[0-9]+\.[0-9]+(-p[0-9]+)?$ ]] \
  || fail "The appVersion '$app_version' must be a release version, without a variant such as '-alpine'"
[[ "$tag" == "$app_version"* && "${tag#"$app_version"}" =~ ^(-[1-9][0-9]*)?$ ]] \
  || fail "Tag '$tag' must be '$app_version' or '$app_version-N'"

# The chart is published only when it changed since the previous tag.
previous=$(git describe --tags --abbrev=0 'HEAD^' 2>/dev/null || true)
if [[ -n "$previous" ]]; then
  changed=$(git diff --name-only "$previous" HEAD -- "${charts[0]}")
  [[ -n "$changed" ]] \
    || fail "The chart did not change since the tag '$previous'; delete that tag if it was not released"
fi

if output=$(docker buildx imagetools inspect "$image:$tag" 2>&1); then
  fail "The image $image:$tag exists; use the next version"
elif [[ "$output" != *"$image:$tag: not found"* ]]; then
  fail "Cannot check whether $image:$tag exists: $output"
fi
