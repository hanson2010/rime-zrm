-- 自然码方案用：大写字母（锁定大写时按下的字母）不进入候选，直接上屏；
-- 输入中途按下时先上屏首选。须在 recognizer 之前。
local kAccepted, kNoop = 1, 2

local function processor(key, env)
  local ctx = env.engine.context
  local code = key.keycode
  if code < 0x41 or code > 0x5a
      or key:release() or key:ctrl() or key:alt() or key:super()
      or ctx:get_option("ascii_mode") then
    return kNoop
  end
  if ctx:is_composing() then
    ctx:commit()
  end
  env.engine:commit_text(string.char(code))
  return kAccepted
end

return processor
