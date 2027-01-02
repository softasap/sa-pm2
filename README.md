sa-pm2
======

[![CI](https://github.com/softasap/sa-pm2/actions/workflows/ci.yml/badge.svg)](https://github.com/softasap/sa-pm2/actions/workflows/ci.yml)

Installs **PM2** (production process manager for Node.js apps) as a global
npm package and wires it for boot:

- `pm2 startup <init> -u <deploy_user>` — generates and enables the
  systemd unit `pm2-<deploy_user>.service` (on boot it runs
  `pm2 resurrect` as the deploy user)
- `pm2 save` — creates the initial `~/.pm2/dump.pm2` so the first boot
  resurrects cleanly

The role optionally provisions Node.js itself (NodeSource major-family
repos on Debian/Ubuntu/EL, Alpine main packages, or per-user nvm), or
attaches to a runtime you already deployed — typically the
[sa-node](https://github.com/softasap/sa-node) role.

Simple
------

Node.js already present (e.g. via `sa-node`):

```YAML
  roles:
    - {
        role: "sa-pm2"
      }
```

Advanced
--------

Let the role provision Node.js first (legacy interface, preserved):

```YAML
  roles:
    - {
        role: "sa-pm2",

        option_install_nodejs: true,
        option_nodejs_install_with_nvm: true,
        option_nodejs_install_with_apt: false,
        nodejs_version: "26.x"
      }
```

Parameters
----------

| Name | Default | Notes |
|------|---------|-------|
| `deploy_user` | connecting ansible user | user whose pm2 daemon manages the apps |
| `pm2_startup` | detected service manager | init system passed to `pm2 startup` (systemd etc.) |
| `pm2_version` | `"7.1.4"` | **pinned** npm release; set `""` to float to npm latest at install time |
| `option_install_nodejs` | `false` | provision Node.js before installing pm2 |
| `option_nodejs_install_with_apt` | `true` | NodeSource repo path (Debian/Ubuntu/EL; Alpine uses its main repo) |
| `option_nodejs_install_with_nvm` | `false` | per-user nvm path (see below) |
| `nodejs_version` | `"26.x"` | NodeSource major family, or exact `M.m.p` (Debian family) |
| `nvm_version` | `"0.42.0"` | nvm release for the nvm path |
| `option_install_default_packages` | `false` | also install `nodejs_global_packages` (`gulp`, `grunt-cli`) |

Version policy
--------------

- **pm2** is pinned: the legacy role installed whatever npm `latest` was
  at provisioning time (2.x/3.x era). The pin keeps converge
  deterministic and the version asserted; bump `pm2_version` to upgrade,
  or set `pm2_version: ""` for floating-latest behavior. pm2 7.x needs
  Node >= 18.
- **Node.js** (when `option_install_nodejs: true`): NodeSource
  major-family repos (bumped from the legacy default `8.x` — Node 8 is
  EOL since 2019, and the legacy pre-2019 apt repo layout is dead).
  On Alpine the role installs the distro-tracked `nodejs` + `npm`
  packages (e.g. Node 18.x on Alpine 3.19-era boxes) — meets the pm2 7
  floor without repo redesign.

Using with nvm
--------------

The nvm path installs nvm into the deploy user's home, sources it from
`~/.profile`, installs `nodejs_version` and aliases it as default. pm2
then installs into the user's nvm prefix (the `pm2 startup` unit points
at that user-local pm2).

Usage with ansible galaxy workflow
----------------------------------

If you installed the sa-pm2 role using the command

`
   ansible-galaxy install softasap.sa-pm2
`

the role will be available in the folder library/sa-pm2

Please adjust the path accordingly.

```YAML

     - {
         role: "softasap.sa-pm2"
       }

```

Defining apps
-------------

The role stops at "pm2 is installed and boot-wired" — app lifecycle is
yours. The canonical pattern (as exercised by the molecule acceptance):

```javascript
// ecosystem.config.js
module.exports = {
  apps: [
    {
      name: 'my-app',
      script: '/srv/my-app/app.js',
      env: { PORT: '3000' }
    }
  ]
};
```

```bash
pm2 start ecosystem.config.js
pm2 save      # persist the list — what the boot unit resurrects
```

Migration notes (2026-12 boilerplate upgrade)
---------------------------------------------

- NodeSource wiring rewritten to the modern repo shape (dearmored
  keyring, `nodistro` suite, origin-based apt pin) — the legacy
  pre-2019 apt layout 404s on every current distro.
- `pm2 startup` and `pm2 save` are now guarded (unit file / dump file),
  making repeated converge idempotent; `pm2 save` really runs as the
  deploy user now (the legacy `become: "{{ deploy_user }}"` was a
  string-as-bool bug that escalated as root).
- Platforms trimmed to what the current boilerplate tests: Ubuntu
  jammy/noble, Debian bookworm/trixie, EL 9, Alpine. Legacy trusty/xenial
  meta dropped.
- Declared-but-dead legacy defaults `option_nodejs_link_globally`,
  `option_integrate_w_bash`, `option_integrate_w_zsh` are dropped (they
  never had any effect in this role; those live in sa-node-nvm).
- Travis CI + legacy `tests/Dockerfile.*` images replaced by GitHub
  Actions + the molecule docker scenario (Ubuntu containers, safe
  cgroup-v2 recipe).

## Migration notes

### From 1.0.0

If you migrate from 1.0.0, grep your playbooks for the variables below — setting any of them now has no effect.

- `option_integrate_w_bash`, `option_integrate_w_zsh`, `option_nodejs_link_globally` — removed. Never read by any task, so setting them had no effect; use the `sa-node-nvm` role instead.

Copyright and license
---------------------

Code licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) or the [MIT License] (http://opensource.org/licenses/MIT).

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join Gitter channel at [Gitter] (https://gitter.im/softasap/)
