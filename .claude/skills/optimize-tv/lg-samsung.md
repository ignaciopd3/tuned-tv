# LG and Samsung

Without root, webOS and Tizen do not let anyone remove or disable their system apps (some preinstalled ones can be
deleted from the home bar). Tell the person first, in one line. What
can be done: turn off the tracking, and open a clean home as an app. Installing it from here has not been tried on a
real TV of either system: say that too.

1. A form, several options: *Turn off tracking (recommended)* · *Clean home app (free-my-tv)*.
2. **Tracking:** give the guide's section 1 in short steps for the person to do with the remote. Menu names change by
   year: if one is not there, ask what they see.
3. **Clean home:** guide the person through section 2 (Developer Mode) and run `uv run run.py scan --json` until `ready`
   is true. On Samsung the TV must name this computer as Host PC.
4. Section 3 downloads and runs free-my-tv, someone else's program (MIT). A form before that: *Install it* · *Not now*.
   Then clone it outside this repo and run its commands. The person types passphrases and signs in, not you.
5. Finish with what was done, how to undo it (`install.py <tv-ip> --uninstall`) and, on LG, that Developer Mode expires
   after about 40 days unless it is renewed.

If it worked, or failed in a new way, offer to open an issue with the model and what happened, without the TV's address
or anything of the household.
