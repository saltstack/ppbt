0.2.3
=====
- Centralize the bundled ``patchelf`` version in a single
  ``PATCHELF_VERSION`` text file at the repo root; all three build
  backends (base ``ppbt``, ``ppbt-cross-x86_64-linux-gnu``,
  ``ppbt-cross-aarch64-linux-gnu``) read from it instead of each
  carrying its own hardcoded copy.  Fixes the 0.2.2 base-``ppbt``
  wheel, which inherited a stale ``PATCHELF_VERSION = "0.18.0"`` in
  the repo-root ``_build.py`` that was never bumped alongside the
  cross packages -- so 0.2.1 and 0.2.2 base wheels on PyPI silently
  shipped the OLD patchelf 0.18.0 with the ``ELF load command
  address/offset not properly aligned`` bug this release series was
  supposed to fix.  Also centralizes ``CT_NG_VER`` in the base
  ``_build.py`` (it was still hardcoded ``"1.26.0"`` after 0.2.2's
  cross-package centralization).


0.2.2
=====
- Resync ``ppbt-cross-x86_64-linux-gnu`` and
  ``ppbt-cross-aarch64-linux-gnu`` so their wheels publish at the
  same version as the base ``ppbt`` wheel.  The 0.2.1 release only
  bumped the base ``__version__``; the cross packages still said
  ``0.2.0`` so PyPI's ``skip-existing`` silently rejected the new
  0.2.0-named cross wheels (which actually contained patchelf
  0.19.3) as duplicates.  Net: 0.2.1 landed on PyPI with the base
  package fixed but both cross packages stale.  Add a
  ``check-version-sync`` pre-commit hook that reads the three
  authoritative ``__version__`` files and fails if any strings
  diverge, so the same release accident cannot recur.
- Fetch crosstool-ng's source tarballs (gcc, binutils, glibc, Linux
  kernel, gmp, mpfr, mpc, isl, expat, gettext, zlib, ...) once per
  workflow run in a new ``fetch-ct-sources`` job and share the
  resulting cache with all four wheel-build jobs via an upload
  artifact.  The two cross configs pin identical component
  versions, so one ``ct-ng source`` run populates everything either
  wheel build later needs; ct-ng's existing
  ``CT_LOCAL_TARBALLS_DIR="${HOME}/src"`` + ``CT_SAVE_TARBALLS=y``
  setup picks up the pre-populated cache without any ppbt or ct-ng
  config changes.  Shrinks the failure surface for flaky GNU mirrors
  from "four chances per release" to "one chance per release" (with
  retry inside the single prefetch job as defense-in-depth).
- Centralize the crosstool-ng version in a single ``CT_NG_VERSION``
  text file at the repo root; both ``packages/cross-*/_build.py``
  and the release workflow's ``fetch-ct-sources`` job read from it
  instead of hardcoding ``1.26.0`` in four places.


0.2.1
=====
- Bump bundled ``patchelf`` from 0.18.0 to 0.19.3.  patchelf 0.18.0
  has a bug (fixed upstream in 0.19.2 via NixOS/patchelf PR #672)
  where ``--set-rpath`` on an ELF with a large symbol table and a
  writable ``.dynamic`` appends a new ``PT_LOAD`` segment whose
  virtual address does not satisfy
  ``(VirtAddr - Offset) % Align == 0``; glibc 2.34+ (Rocky Linux 9,
  Photon OS 4, Amazon Linux 2) then rejects the ELF at load time with
  ``ELF load command address/offset not properly aligned``.  pyzmq's
  ``_zmq.so`` (bundled libzmq + libsodium, writable ``.dynamic`` from
  CPython 3.14's sysconfig ``-Wl,-z,relro``) was the trigger
  discovered downstream in relenv.  Upstream patchelf tracks this as
  https://github.com/NixOS/patchelf/issues/446 and
  https://github.com/NixOS/patchelf/pull/672.


0.2.0
=====
- Cross toolchains are now shipped as separate PyPI packages:
  ``ppbt-cross-aarch64-linux-gnu`` (aarch64 target, runs on x86_64 host)
  and ``ppbt-cross-x86_64-linux-gnu`` (x86_64 target, runs on aarch64).
  The base ``ppbt`` wheel stays lean (native toolchain only), and
  cross-compile users opt in via extras:
  ``pip install ppbt[cross-aarch64-linux-gnu]`` /
  ``pip install ppbt[cross-x86_64-linux-gnu]`` /
  ``pip install ppbt[cross-all]``.  Cross packages register themselves
  via the ``ppbt.toolchains`` entry point so base ``ppbt`` discovers
  them at import time.
- New public API: ``ppbt.archive_for(triplet)``,
  ``ppbt.toolchain_for(triplet)``, ``ppbt.available_triplets()``.
  ``ppbt.extract()`` and ``ppbt.environ()`` grow a ``triplet=`` kwarg
  defaulting to the host triplet for backward compatibility.
- Editable installs (``pip install -e``) now skip the full
  crosstool-ng build, so developers can iterate on ppbt without
  spending an hour per install.


0.1.8
=====
- Refactor to support early import of ppbt.common at relenv runtime.


0.1.7
=====
- Use tar instead of tarfile to create toolchain tarballs


0.1.6
=====

This is the release of ppbt. ppbt provides a gnu toolchain that can be used to
build c extensions for python packages. This first version uses glibc 2.17 for
maximum portability.
