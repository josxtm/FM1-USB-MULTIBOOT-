# F04-R11 consolidation manifest

Local ZIP SHA256: e1a93274c9aae6253a36c67574aacd60a17da81e6b954954a99943218aa98e99

Verified local source SHA256:
```
f08101dfa5161708fe253ff7a04f162a98158e1e5aabc5985a04cb2316eaccf1  bot_write.py
e955c3efb8138d4047473b7302d9e0ed26376cc23d4bf4202433e26ee13c4e30  bounded_run.py
e3d25f0b654b9eb32b74f435bea749b76984908d842200ba62de85b3b4913f2f  guarded.py
c0373a38659eeda796e851543300667a34ca928d5051e93d279ca6a91344fb37  test_integrated.py
82690f31b98599dba426c39d22d5082f7ed00e49e4cbad9ad15ba3d6161b8e6c  test_limits.py
526971689bcf63a8a3e43ae9fb2e705e72af03a9c889d62d034e85c491d167ef  test_read.py
06cb4f92c5c2ad58fbcb8ef36cce783a2ab5bc0fcd9a23b1be6ff15daf518cd6  test_reallocation.py
d36a09706eccd88d56beeaedf6dc0a4d73c29141635bc39270d826c66e3b198e  test_worker.py
aa44a81cf3b761525a423a21a40a06f8bc69ba94de3fef22695e0202b86e67cb  write_adapter.py
82d9d65351cdcf8133c8233c878e192aa14ff8818fa664ec6ad9d6e6fd5f9bb6  fat_read.c
```
Prior log: 17/17 PASS, 5.873s, issue #263 comment 7887861340. No new execution claimed.
Journal logical payload bound: state and pending each <=1 MiB under trusted exclusive directory; combined <=2 MiB excluding filesystem overhead and unrelated files. Not an OS global quota.
Source ZIP not yet published by this manifest. Rust unavailable. NO-GO integral closure, no promotion or hardware.
