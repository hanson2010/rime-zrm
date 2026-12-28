-- 自然码方案用：标点候选的注释。
-- 去掉 librime 自动添加的「〔半角〕」「〔全角〕」；外形相近的间隔号、连接号和破折号注明其 Unicode 名称。
local half, full = "〔半角〕", "〔全角〕"
local names = {
  ["·"] = "(MIDDLE DOT)",          -- U+00B7
  ["‧"] = "(HYPHENATION POINT)",   -- U+2027
  ["–"] = "(EN DASH)",             -- U+2013
  ["—"] = "(EM DASH)",             -- U+2014
}

local function filter(input, env)
  for cand in input:iter() do
    if cand.type == "punct" then
      local name = names[cand.text]
      if name then
        cand.comment = name
      elseif cand.comment == half or cand.comment == full then
        cand.comment = ""
      end
    end
    yield(cand)
  end
end

return filter
