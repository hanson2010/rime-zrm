-- 多行自定义短语：短语中的 \n（反斜杠加 n）表示换行。
-- 候选栏中显示为 ⏎，上屏时换成真正的换行。
local MARK = "⏎"
local TYPE = "zrm_multiline"

local function init(env)
  env.real = {}  -- 候选文字（含 ⏎）→ 上屏文字（含换行）
  -- 带分组号连接，在引擎上屏之前执行，把选中的候选换成上屏文字
  env.conn = env.engine.context.commit_notifier:connect(function(ctx)
    local cand = ctx:get_selected_candidate()
    if cand and cand.type == TYPE then
      local real = env.real[cand.text]
      if real then cand.text = real end
    end
  end, 0)
end

local function fini(env)
  env.conn:disconnect()
end

local function func(input, env)
  for cand in input:iter() do
    if cand.text:find("\\n", 1, true) then
      local shown = (cand.text:gsub("\\n", MARK))
      env.real[shown] = (cand.text:gsub("\\n", "\n"))
      yield(Candidate(TYPE, cand.start, cand._end, shown, cand.comment))
    else
      yield(cand)
    end
  end
end

return { init = init, func = func, fini = fini }
