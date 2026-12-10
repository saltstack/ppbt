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
