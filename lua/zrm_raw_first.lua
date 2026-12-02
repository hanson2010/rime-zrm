-- 英文方案用：把输入的原始字母作为第一个候选，
-- 使空格、标点和回车按原样上屏，词库中的单词只作为后续候选。
local function filter(input, env)
  local ctx = env.engine.context
  local first = true
  for cand in input:iter() do
    if first then
      first = false
      local raw = ctx.input:sub(cand.start + 1, cand._end)
      if raw ~= "" and cand.text ~= raw then
        yield(Candidate("raw", cand.start, cand._end, raw, ""))
      end
    end
    yield(cand)
  end
end

return filter
