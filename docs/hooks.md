# Hooks & plugins

Plugins in `.opencode/plugins/*.ts` subscribe to session/tool/command/LSP/compaction events. Shipped: token-guard (secret + output cap), memory-capture (opt-in session log), telegram-notify (idle alert). Hooks must be fast and defensive.
