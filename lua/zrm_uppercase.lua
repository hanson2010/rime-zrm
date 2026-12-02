-- 自然码方案用：以大写字母开头的输入（recognizer 的 uppercase 规则）
-- 显示为候选，按空格或点选上屏。
local function translator(input, seg, env)
  if seg:has_tag("uppercase") then
    yield(Candidate("raw", seg.start, seg._end, input, ""))
  end
end

return translator
