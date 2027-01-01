# Native commands by API path

Use `wqb find METHOD /path` with either a template or a concrete ID. Append `--help` to a command below for required arguments. Use the native command when it covers the task.

Across 151 platform paths, 199 method mappings are direct. Two historical feed paths point to filtered reads of `/users/self/messages`. The registry also records protocol metadata and advertised methods. See [verification scope](api_refresh_20270101.md).

| Method | Platform path | Command |
| --- | --- | --- |
| GET | `/achievements` | `wqb platform achievements` |
| GET | `/achievements/{achievement_id}/icon` | `wqb platform achievement-icon` |
| GET | `/agreements` | `wqb platform agreements` |
| GET | `/agreements/privacy-policy` | `wqb platform privacy-policy` |
| GET | `/agreements/referral-agreement` | `wqb platform referral-agreement` |
| POST | `/agreements/{agreement_id}/accept` | `wqb platform agreement-accept` |
| GET | `/agreements/{agreement_id}/agreement` | `wqb platform agreement` |
| POST | `/agreements/{agreement_id}/reject` | `wqb platform agreement-reject` |
| GET | `/alphas` | `wqb alpha all` |
| GET | `/alphas/distribution` | `wqb alpha distribution` |
| GET | `/alphas/lists` | `wqb alpha lists` |
| GET | `/alphas/sample-alpha-id-walkthrough` | `wqb alpha walkthrough` |
| GET | `/alphas/super-selection` | `wqb alpha super-selection` |
| GET | `/alphas/unsubmitted` | `wqb alpha unsubmitted` |
| GET | `/alphas/{alpha_id}` | `wqb alpha get` |
| PATCH | `/alphas/{alpha_id}` | `wqb alpha patch` |
| GET | `/alphas/{alpha_id}/alphas` | `wqb alpha related` |
| GET | `/alphas/{alpha_id}/check` | `wqb alpha check` |
| GET | `/alphas/{alpha_id}/correlations` | `wqb alpha correlation base` |
| GET | `/alphas/{alpha_id}/correlations/power-pool` | `wqb alpha correlation power-pool` |
| GET | `/alphas/{alpha_id}/correlations/prod` | `wqb alpha correlation prod` |
| GET | `/alphas/{alpha_id}/correlations/self` | `wqb alpha correlation self` |
| GET | `/alphas/{alpha_id}/performance-comparison` | `wqb alpha performance-comparison` |
| GET | `/alphas/{alpha_id}/recordsets` | `wqb alpha recordsets` |
| GET | `/alphas/{alpha_id}/recordsets/pnl` | `wqb alpha pnl` |
| GET | `/alphas/{alpha_id}/recordsets/sharpe` | `wqb alpha sharpe` |
| GET | `/alphas/{alpha_id}/recordsets/turnover` | `wqb alpha turnover` |
| GET | `/alphas/{alpha_id}/recordsets/yearly-stats` | `wqb alpha yearly-stats` |
| GET | `/alphas/{alpha_id}/recordsets/{record_set_name}` | `wqb alpha recordset` |
| GET | `/alphas/{alpha_id}/submit` | `wqb alpha submit-status` |
| POST | `/alphas/{alpha_id}/submit` | `wqb alpha submit` |
| GET | `/alphas/{alpha_id}/tutorial` | `wqb alpha tutorial` |
| GET | `/authentication` | `wqb auth status` |
| POST | `/authentication` | `wqb auth login` |
| DELETE | `/authentication` | `wqb auth logout` |
| HEAD | `/authentication` | `wqb auth head` |
| GET | `/authentication/brainlabs` | `wqb auth brainlabs` |
| GET | `/authentication/persona` | `wqb auth persona` |
| GET | `/authentication/support` | `wqb auth support` |
| GET | `/authentication/workday` | `wqb auth workday` |
| GET | `/captcha` | `wqb platform captcha` |
| GET | `/competition-levels` | `wqb config competition-levels` |
| GET | `/competition-levels/{competition_level_id}/icon` | `wqb platform competition-level-icon` |
| GET | `/competitions` | `wqb competition list` |
| GET | `/competitions/spc/submissions` | `wqb competition spc submissions` |
| POST | `/competitions/spc/submissions` | `wqb competition spc create-submission` |
| OPTIONS | `/competitions/spc/submissions` | `wqb competition spc submission-options` |
| GET | `/competitions/spc/submissions/{submission_id}` | `wqb competition spc submission-history` |
| PUT | `/competitions/spc/submissions/{submission_id}` | `wqb competition spc update-submission --method PUT` |
| PATCH | `/competitions/spc/submissions/{submission_id}` | `wqb competition spc update-submission` |
| GET | `/competitions/{competition_id}` | `wqb competition get` |
| POST | `/competitions/{competition_id}/accept` | `wqb competition accept` |
| GET | `/competitions/{competition_id}/agreement` | `wqb competition agreement` |
| POST | `/competitions/{competition_id}/agreement` | `wqb competition agreement --method POST` |
| GET | `/competitions/{competition_id}/alphas/{alpha_id}/before-and-after-performance` | `wqb alpha competition-compare` |
| GET | `/competitions/{competition_id}/banner` | `wqb competition banner` |
| GET | `/competitions/{competition_id}/boards/{board_type}` | `wqb competition leaderboard` |
| GET | `/competitions/{competition_id}/icon` | `wqb competition icon` |
| POST | `/competitions/{competition_id}/reject` | `wqb competition reject` |
| GET | `/competitions/{competition_id}/submissions` | `wqb competition submissions` |
| POST | `/competitions/{competition_id}/submissions` | `wqb competition upload` |
| GET | `/configuration` | `wqb config platform` |
| GET | `/consultant` | `wqb consultant get` |
| GET | `/consultant-datasets` | `wqb consultant datasets` |
| GET | `/consultant-information/consultant-dos-and-donts` | `wqb consultant dos-and-donts` |
| GET | `/consultant-information/consultant-faqs` | `wqb consultant faqs` |
| GET | `/consultant-information/osmosis-allocation-guide-consultants` | `wqb consultant osmosis-guide` |
| GET | `/consultant-information/visualization-tool` | `wqb consultant visualization-tool` |
| GET | `/consultant-program` | `wqb consultant program` |
| GET | `/consultant-program/{language}` | `wqb consultant program-language` |
| GET | `/consultant/boards` | `wqb consultant boards list` |
| GET | `/consultant/boards/genius` | `wqb consultant boards genius` |
| OPTIONS | `/consultant/boards/genius` | `wqb consultant boards genius --method OPTIONS` |
| GET | `/consultant/boards/leader` | `wqb consultant boards leader` |
| OPTIONS | `/consultant/boards/leader` | `wqb consultant boards leader --method OPTIONS` |
| GET | `/consultant/boards/spc` | `wqb consultant boards spc` |
| OPTIONS | `/consultant/boards/spc` | `wqb consultant boards spc --method OPTIONS` |
| GET | `/consultant/boards/{board_type}` | `wqb competition leaderboard --scope consultant` |
| OPTIONS | `/consultant/boards/{board_type}` | `wqb competition leaderboard --scope consultant --method OPTIONS` |
| GET | `/consultant/summary` | `wqb consultant summary` |
| GET | `/data-categories` | `wqb data categories` |
| GET | `/data-fields` | `wqb data fields` |
| GET | `/data-fields/summary` | `wqb data fields-summary` |
| GET | `/data-fields/{field_id}` | `wqb data field` |
| POST | `/data-fields/{field_id}/visualize` | `wqb data visualize` |
| GET | `/data-sets` | `wqb data datasets` |
| GET | `/data-sets/search` | `wqb data dataset-search` |
| POST | `/data-sets/search` | `wqb data dataset-search --method POST` |
| GET | `/data-sets/{dataset_id}` | `wqb data dataset` |
| POST | `/errors/api/2/envelope` | `wqb errors envelope` |
| GET | `/events` | `wqb event list` |
| OPTIONS | `/events` | `wqb event options` |
| GET | `/events/{event_id}` | `wqb event get` |
| GET | `/messages` | `wqb platform messages` |
| GET | `/messages/announcements` | `wqb user messages --type ANNOUNCEMENT` |
| GET | `/messages/notifications` | `wqb user messages --type NOTIFICATION` |
| GET | `/messages/{message_id}` | `wqb platform message` |
| PUT | `/messages/{message_id}` | `wqb platform message-update` |
| PATCH | `/messages/{message_id}` | `wqb platform mark-read` |
| GET | `/operators` | `wqb data operators` |
| POST | `/proto-user` | `wqb account proto-user` |
| GET | `/search` | `wqb search` |
| GET | `/simulations` | `wqb simu list` |
| POST | `/simulations` | `wqb simu create` |
| OPTIONS | `/simulations` | `wqb simu options` |
| GET | `/simulations/super-selection` | `wqb simu super-selection` |
| POST | `/simulations/super-selection` | `wqb simu super-selection --method POST` |
| GET | `/simulations/{simulation_id}` | `wqb simu get` |
| DELETE | `/simulations/{simulation_id}` | `wqb simu cancel` |
| GET | `/suggest/examples` | `wqb suggest examples` |
| POST | `/suggest/examples` | `wqb suggest examples --method POST` |
| GET | `/suggest/expression` | `wqb suggest expression` |
| POST | `/suggest/expression` | `wqb suggest expression --method POST` |
| GET | `/suggest/fastexpr` | `wqb suggest fastexpr` |
| POST | `/suggest/fastexpr` | `wqb suggest fastexpr --method POST` |
| GET | `/suggest/fields` | `wqb suggest fields` |
| POST | `/suggest/fields` | `wqb suggest fields --method POST` |
| GET | `/tags` | `wqb platform tags` |
| POST | `/tags` | `wqb tag create` |
| OPTIONS | `/tags` | `wqb tag options` |
| GET | `/tags/{tag_id}` | `wqb tag get` |
| PATCH | `/tags/{tag_id}` | `wqb tag update` |
| DELETE | `/tags/{tag_id}` | `wqb tag delete` |
| GET | `/tags/{tag_id}/correlations/inner` | `wqb tag inner` |
| GET | `/tags/{tag_id}/correlations/self` | `wqb tag self` |
| GET | `/teams` | `wqb platform teams` |
| POST | `/teams` | `wqb team create` |
| GET | `/teams/{team_id}` | `wqb team get` |
| PUT | `/teams/{team_id}` | `wqb team replace` |
| PATCH | `/teams/{team_id}` | `wqb team update` |
| OPTIONS | `/teams/{team_id}` | `wqb team options` |
| POST | `/teams/{team_id}/accept` | `wqb team accept` |
| GET | `/teams/{team_id}/agreement` | `wqb team agreement` |
| GET | `/teams/{team_id}/alphas/{alpha_id}/before-and-after-performance` | `wqb alpha team-compare` |
| POST | `/teams/{team_id}/reject` | `wqb team reject` |
| POST | `/teams/{team_id}/terminate` | `wqb team terminate` |
| GET | `/tutorial-pages` | `wqb tutorial pages` |
| GET | `/tutorial-pages/{page_id}` | `wqb tutorial page` |
| GET | `/tutorial/{tutorial_slug}` | `wqb tutorial slug` |
| GET | `/tutorials` | `wqb tutorial list` |
| GET | `/user/email/change` | `wqb account email-change` |
| POST | `/user/email/change` | `wqb account email-change --method POST` |
| GET | `/user/email/reverify` | `wqb account email-reverify` |
| POST | `/user/email/reverify` | `wqb account email-reverify --method POST` |
| GET | `/user/email/verify` | `wqb account email-verify` |
| POST | `/user/email/verify` | `wqb account email-verify --method POST` |
| GET | `/user/password/change` | `wqb account password-change` |
| POST | `/user/password/change` | `wqb account password-change --method POST` |
| GET | `/user/password/forgot` | `wqb account password-forgot` |
| POST | `/user/password/forgot` | `wqb account password-forgot --method POST` |
| GET | `/user/password/reset` | `wqb account password-reset` |
| POST | `/user/password/reset` | `wqb account password-reset --method POST` |
| GET | `/user/token` | `wqb account token` |
| POST | `/user/token` | `wqb account token --method POST` |
| GET | `/users` | `wqb user list` |
| GET | `/users/self` | `wqb user self` |
| PATCH | `/users/self` | `wqb user update` |
| GET | `/users/self/achievements` | `wqb user achievements` |
| GET | `/users/self/activities/pyramid-alphas` | `wqb user pyramid-alphas` |
| GET | `/users/self/activities/pyramid-multipliers` | `wqb user pyramid-multipliers` |
| GET | `/users/self/activities/simulations` | `wqb user simulation-activity` |
| GET | `/users/self/activities/submissions` | `wqb user submission-activity` |
| GET | `/users/self/agreements` | `wqb user agreements` |
| GET | `/users/self/alphas` | `wqb alpha list` |
| GET | `/users/self/alphas/summary` | `wqb user alphas-summary` |
| GET | `/users/self/alphas/{alpha_id}/before-and-after-performance` | `wqb alpha compare` |
| GET | `/users/self/consultant/summary` | `wqb user consultant-summary` |
| GET | `/users/self/consultant/tutorial/summary` | `wqb user consultant-tutorial-summary` |
| PATCH | `/users/self/consultant/tutorial/summary` | `wqb user consultant-tutorial-patch` |
| GET | `/users/self/messages` | `wqb user messages` |
| GET | `/users/self/messages/summary` | `wqb user messages-summary` |
| PATCH | `/users/self/messages/summary` | `wqb user messages-summary-patch` |
| GET | `/users/self/pyramid/alphas` | `wqb user pyramid-alpha-summary` |
| GET | `/users/self/streak` | `wqb user streak` |
| GET | `/users/self/tags` | `wqb user tags` |
| GET | `/users/self/teams` | `wqb user teams` |
| GET | `/users/self/themes` | `wqb user themes` |
| GET | `/users/self/tutorial/steps` | `wqb user tutorial-steps` |
| GET | `/users/self/tutorial/summary` | `wqb user tutorial-summary` |
| POST | `/users/self/tutorial/summary` | `wqb user tutorial-start` |
| PATCH | `/users/self/tutorial/summary` | `wqb user tutorial-update` |
| GET | `/users/{user_id}` | `wqb user get` |
| GET | `/users/{user_id}/achievements` | `wqb user user-achievements` |
| GET | `/users/{user_id}/activities` | `wqb user user-activities` |
| GET | `/users/{user_id}/activities/diversity` | `wqb user user-diversity` |
| GET | `/users/{user_id}/activities/{activity_name}` | `wqb user activity` |
| GET | `/users/{user_id}/alphas` | `wqb user user-alphas` |
| OPTIONS | `/users/{user_id}/alphas` | `wqb user user-alphas-options` |
| GET | `/users/{user_id}/competitions` | `wqb user user-competitions` |
| GET | `/users/{user_id}/consultant` | `wqb user consultant` |
| GET | `/users/{user_id}/consultant/summary` | `wqb user consultant-summary` |
| POST | `/users/{user_id}/osmosis/scale-points` | `wqb user osmosis-scale` |
| GET | `/users/{user_id}/osmosis/scale-points/ALL` | `wqb user osmosis-scale-status` |
| GET | `/users/{user_id}/osmosis/summary` | `wqb user osmosis-summary` |
| GET | `/users/{user_id}/profile` | `wqb user profile` |
| GET | `/users/{user_id}/researcher` | `wqb user researcher` |
| GET | `/users/{user_id}/resume` | `wqb user resume` |
| GET | `/users/{user_id}/settings/simulation` | `wqb user user-simulation-settings` |
| POST | `/users/{user_id}/settings/simulation` | `wqb user simulation-settings-set` |
| OPTIONS | `/users/{user_id}/settings/simulation` | `wqb user simulation-settings-options` |
| GET | `/video-courses` | `wqb platform video-courses` |
