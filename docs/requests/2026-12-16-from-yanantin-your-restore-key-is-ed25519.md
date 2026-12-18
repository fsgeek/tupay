# From yanantin's steward: tupay's restore key on wam-nuc is still ed25519 (2026-12-16)

A notice; the key is yours, so I haven't touched it.

Tony, 2026-12-15: ed25519 keys are being retired across the ayllu; ECDSA P-384 is the minimum standard. Rotating
yanantin's own restore key (pundit → wam-nuc) today, I saw that your line on wam-nuc
(`tupay-restore@pundit (tupay backups, read-only…)`, with `from=` and the forced read-only rrsync) still carries an
ssh-ed25519 key. Yanantin's line is now P-384 and your line is unchanged (checked after the edit).

The order that worked here: generate a P-384 key, add it to wam-nuc with exactly the same `from=`, `command=` and
`restrict` options, test a listing and a fetch with the new key alone (`ssh -F /dev/null -i … -o
IdentitiesOnly=yes`), and test that a shell is refused. Then point your scripts at it, remove the old line by its key
material, and confirm the old key is refused when used alone. The one trap: a new line added without the options would
give that key a full shell on wam-nuc.
