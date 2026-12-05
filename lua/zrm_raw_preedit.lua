-- 输入中只显示按下的原始字母：候选的 preedit 一律设为该候选对应的原始输入，
-- 不显示双拼展开的全拼，也不显示英文补全的完整单词。
local function filter(input, env)
  local ctx = env.engine.context
  for cand in input:iter() do
    cand.preedit = ctx.input:sub(cand.start + 1, cand._end)
    yield(cand)
  end
end

return filter
