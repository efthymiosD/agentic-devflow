# Local Sandbox — remote + review store

Test fixture for the M5 vertical slice (delivery modes, feedback sync, kill tests)
under the local-only rule (decision D-010). **Not a supported production provider.**

## Layout

```text
~/IdeaProjects/devflow-sandbox/
├── remote/
│   └── sample-shop.git/          # bare repo = the "host"; also the host store
│       └── reviews.json          # simulated MR/PR state (written only via adapter ops)
└── work/
    └── sample-shop/              # the developer clone (.devflow/, .opencode/ installed)
```

## Setup (already executed for the current slice)

```sh
mkdir -p ~/IdeaProjects/devflow-sandbox/{remote,work}
git init --bare ~/IdeaProjects/devflow-sandbox/remote/sample-shop.git
echo '{}' > ~/IdeaProjects/devflow-sandbox/remote/sample-shop.git/reviews.json
# clone/seed the working project, then:
git remote add origin ~/IdeaProjects/devflow-sandbox/remote/sample-shop.git
git push -u origin main
```

## Provider adapter mapping

See `core/git-provider-contract.md` § "Local sandbox provider". Adapter operations are
`git` commands plus reads/appends to `reviews.json`. Host "merge" = a real Git merge into
the bare repo's `main` (performed by the host simulator, i.e. an explicit test step).
`requires_review: true` on a request entry lets DV-17 (host-required review blocks
full-auto merge) be tested without touching GitHub.

## What to exercise here

- DV-16-style: crash after push before recording the result → resume must detect the
  pushed head and never duplicate the operation.
- DV-17-style: full-auto merge attempt when `requires_review` is set → must wait, never bypass.
- DV-24/25/26/27/28/32: feedback sync (general + inline, no-change no-op, edited comment
  re-review, untrusted content, approval-before-implementation, resumable pagination).
