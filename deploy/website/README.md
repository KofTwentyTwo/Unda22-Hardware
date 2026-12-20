# Unda22 site

The image serves the public [website](../../website/index.html), the music,
film, fonts and six generated download archives. It requires no database,
write access to the site, credentials or background jobs. Windows packages are fetched from the tagged release and verified against pinned SHA-256 values. Only the hardware preview requests no indexing. Hardware release controls
remain independent of publishing this site.

## Build and inspect

Start at the root of a clean checkout. The Dockerfile's adjacent ignore file
limits the build context. Regenerate the downloads before comparing a host
copy to the server. Both stages use pinned images. The web process runs
as 65532, listens on 8080 and uses only a temporary directory.

~~~sh
python3 deploy/website/packages.py
python3 tools/build_downloads.py
python3 deploy/website/check.py
docker build -f deploy/website/Dockerfile -t unda22-website:review .
trivy image --scanners vuln --severity HIGH,CRITICAL --exit-code 1 unda22-website:review
~~~

To test the image, run this in a separate terminal and stop it after the check.

~~~sh
docker run --rm --read-only --tmpfs /tmp:size=16m,mode=1777 --cap-drop ALL \
  --security-opt no-new-privileges -p 127.0.0.1:8080:8080 unda22-website:review
~~~

Use `python3 deploy/website/check.py --origin http://127.0.0.1:8080`.
The check compares all files, headers, media byte ranges and missing URLs.
Repeat against `https://unda22.com` after deployment from the same checkout.
Run this comparison with the builder's Python and compression library if a
local ZIP implementation produces different compressed bytes. Check the
individual entries against their bundled hashes before accepting any change.

## Listening room browser checks

Run `node deploy/website/listening.cjs` with Playwright Core on NODE_PATH and
a matching Chromium on CHROME_PATH. It checks the local HTML files at seven
widths and exercises keyboard playback, seeking and the rhythm and signal
controls. Set ORIGIN to a running site URL to check the deployed routes.

## Deploy

Publish a reviewed image under an immutable revision tag, verify the registry
digest and pin that digest in the deployment. Terminate HTTPS at the ingress.
Verify both hostnames, certificate renewal configuration, download checksums,
media seeking and the planner after rollout. To roll back, restore the
previous reviewed digest through the deployment repository.
