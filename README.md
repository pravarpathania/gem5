# Custom gem5 Simulator with qos and 8x8 mesh xy

There are two main branches:

stable: This branch contains the working and verified code.

dev: This branch is used for ongoing development and experimentation.


Git Workflow Instructions
1. Clone the repository
bash
Copy
Edit
git clone (https://github.com/pravzpathania/gem5)
cd gem5


2. Switching between branches


Use the following to change branches:
git checkout dev        # switch to development branch
git checkout stable     # switch to stable branch


3. Making commits
After making your changes:
git add .
git commit -m "your message here" --no-verify
Use --no-verify to bypass gem5’s formatting hooks (useful during prototyping).

4. Creating a new feature or user branch (e.g., dev1)
If you're a second user or want to try something new:
git checkout dev
git checkout -b dev1    # creates a new branch from dev
Make changes and commit them as needed. You can later merge or cherry-pick changes back into dev as appropriate.

5. Forcefully pushing dev to stable (overwrite stable)
If you want to replace stable with the contents of dev (not a merge):
⚠️ This will override all history in the stable branch with the current dev branch contents.

git checkout stable
git reset --hard dev           # reset stable to match dev exactly
git push origin stable --force

Notes
Do not commit directly to stable unless you're force-pushing.
Always make sure to test thoroughly before pushing to stable.