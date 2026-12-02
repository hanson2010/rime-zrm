-- 英文方案用：开关 en_raw 打开（「字母」）时，可打印字符直接交给应用，
-- 不进入输入、不显示候选。组合键（如切换方案的 Control+Shift+1）不受影响。
local kRejected, kNoop = 0, 2

local function processor(key, env)
  local ctx = env.engine.context
  if not ctx:get_option("en_raw") or ctx:is_composing() then
    return kNoop
  end
  if key:release() or key:ctrl() or key:alt() or key:super() then
    return kNoop
  end
  local ch = key.keycode
  if ch >= 0x20 and ch < 0x7f then
    return kRejected
  end
  return kNoop
end

return processor
