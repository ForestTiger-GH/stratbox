# When did the window last save?

Work 06 under DEC-309. Use all five routes and the exact cuts of coverage/SRC-287. An analyst is deciding whether a changed choice was lost. An operator is deciding whether exit recorded a recent case. The distinction matters even with a single writer, valid input and one installation. This is static reasoning with fictional values. The earlier G009 182 example injects a writer failure directly. It cannot establish the behavior of a resize or the fate of a live window.

## 1. Read the file too late and it can already be different

At R/context.py 129 load the configuration before resolving the later session selector. Missing configuration can trigger creation. Invalid text and failed numeric conversion take different error paths. If startup continues, R/bootstrap.py 132–141 loads and reconciles history before a window exists. M 18–30,95–119 calls the mode save and can collect a scenario and save its identity while constructing the window. Only then does Q/main.py 28–37 read the current preference object, request its width and height and show the window. A read of valid JSON can therefore precede a failure writing it back before display. The outer handler attempts an unclean mark. A missing window says nothing decisive about earlier activity. Keep a permitted original before another attempt.

At R/config.py 13–16,54–57, a missing width can also produce 1,440. Thus an observed request for 1,440 cannot distinguish an explicit earlier width, a missing field or newly created defaults. Nor can that request establish the actual platform geometry.

## 2. Change only the second action

Take an already open window with the same complete settings in memory and on disk. The saved start tab is Case and the filter is All. In Settings choose Parameters. At Q/dialogs/settings_dialog.py 64–67 and R/user_preferences.py 52–74 the preferred tab becomes parameters before the whole object is written. Assume failure before any bytes change. There is no rollback in these calls. The open drawer need not follow the preference. On a clean separate read of the unmodified file the start tab remains Case.

Now assume the same window and object remain usable, the storage problem is fixed and only the top filter changes to Running. S/top_bar.py 41–46,72–83 emits the choice. S/body.py 78 and R/user_preferences.py 61–74 set the filter and rewrite the complete object. A successful write can carry both changes. It need not show that the original save worked. Instead open a case and the tab can be replaced as in EVD-059 §2. Instead interrupt the first write after an incomplete opening field and the configuration can be unreadable. A later successful whole write can also erase evidence of the damage. These are alternative histories, not proposed live diagnostics.

## 3. Move the failure across the close call

With an earlier width of 1,440, resize to 1,777. In the actual caller population only M 344 passes the window dimensions. Before that call even a successful unrelated filter save can still serialize 1,440. The synthetic direct call at 182.109–116 starts at a later point. Only once the dimensions reach R/user_preferences.py 53–56 does the memory-versus-file split of SYN-278 §3 apply.

At M 332–352 and Q/scenario_coordinator.py 57–60,78–92,140–150 close stops admission and requests cancellation. A busy return ignores the event before either save. The idle signal provides another opportunity. Once clear, an existing client closes first, then dimensions enter the preference save, then history is saved, then the base handler is called. An exception in a preceding call can prevent every following call in this invocation. Do not infer the final framework or process state.

At A/history/persistence.py 65–69,133–143 each list uses a separate temporary file and replacement. If replacement of events fails before it takes effect after a successful cases replacement, the cases can be newer than events. Conversely, if preference writing fails, none of these five writes starts on this path. Earlier attempts at M 298–305 can already have updated the history independently. Q/main.py 38–46 governs the separate event loop return. A clean marker cannot prove equality of list generations.

Return under 04 for a linked correction. Keep the two reader actions separate. Preserve evidence before another change and establish the actual attempt independently before any repeat. Reopen for a changed caller, rollback, joint persistence guarantee, new start path or evidence about event dispatch after an exception.
