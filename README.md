# nashel.org

[www.nashel.org](https://www.nashel.org/) is a static GitHub Pages site.
Edit the HTML and assets directly. The local tools use Python 3.9+ with no packages to install.

## Preview

From the repository root, run `./_dev/run serve` and open
[the local homepage](http://127.0.0.1:8000/). Save changes and refresh the browser.
Stop with Control-C. Use `./_dev/run serve --port 8080` if port 8000 is busy.
The preview serves static files only and does not run Jekyll.

## Check changes

Run `./_dev/run check` before committing. It checks the homepage, the custom
domain in CNAME, local HTML href and src paths, and HTML fragment IDs.
It skips external URLs and links inside CSS. Check the layout at phone and desktop
widths in the browser. GitHub Actions runs the same command on pushes and pull
requests once the workflow is on GitHub.

## Review and publish

On Macs where Git prompts for the Xcode license and standalone Command Line
Tools are installed, select those tools for the current terminal session with
`export DEVELOPER_DIR=/Library/Developer/CommandLineTools`.
The preview and check commands select them automatically.

Start future changes from an up-to-date master branch in a clean checkout.

```sh
git switch master
git pull --ff-only
git switch -c homepage-redesign
```

Review `git status` and `git diff`, stage the intended files, and commit.
When ready to share, push the branch with `git push -u origin HEAD` and open
a pull request against master. Confirm the publishing source in Settings → Pages
before merging. Treat a merge to master as a potential production deployment.
After publishing, verify the live homepage and assets over HTTPS.
