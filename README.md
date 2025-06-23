# Custom gem5 Simulator with QoS and 8x8 Mesh XY

This repository contains a custom gem5 simulator implementation with Quality of Service (QoS) features and 8x8 mesh XY routing.


## Repository Structure
- **MFDFA_gem5** has the MFDFA functions etc
- **configs/qos** has test.py (SE mode) and test_fs.py scripts.
- The scripts requires changing kernel runtime setting for performance evaluation: use the command:
```bash
sudo sh -c "echo 1 > /proc/sys/kernel/perf_event_paranoid"
```
to do this before running.
- **To run test script use:**
```bash
build/X86/gem5.opt configs/qos/test.py
```

## Branch Structure

There are two main branches:

- **`stable`**: Contains the working and verified code
- **`dev`**: Used for ongoing development and experimentation

## Git Workflow Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/pravzpathania/gem5
cd gem5
```

### 2. Switching Between Branches

Use the following commands to change branches:

```bash
git checkout dev        # Switch to development branch
git checkout stable     # Switch to stable branch
git push origin branch # add the correct branch name while pushing
```

### 3. Making Commits

After making your changes:

```bash
git add .
git commit -m "your message here" --no-verify
```

> **Note:** Use `--no-verify` to bypass gem5's formatting hooks (useful during prototyping).

### 4. Creating a New Feature or User Branch

If you're a second user or want to try something new:

```bash
git checkout dev
git checkout -b dev1    # Creates a new branch from dev
```

Make changes and commit them as needed. You can later merge or cherry-pick changes back into `dev` as appropriate.

### 5. Forcefully Pushing Dev to Stable (Overwrite Stable)

If you want to replace `stable` with the contents of `dev` (not a merge):

⚠️ **Warning:** This will override all history in the stable branch with the current dev branch contents.

```bash
git checkout stable
git reset --hard dev           # Reset stable to match dev exactly
git push origin stable --force
```

## Important Notes

- **Do not commit directly to `stable`** unless you're force-pushing
- **Always test thoroughly** before pushing to `stable`
- The `--no-verify` flag bypasses gem5's formatting hooks, which can be useful during prototyping but should be used carefully

