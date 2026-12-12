require "open3"
require "json"

Dir.chdir(__dir__)
def load_rows(file, header: true)
  rows = File.readlines(file, chomp: true).drop(header ? 1 : 0).map { |l| l.split("|") }
  abort "duplicate ids" unless rows.map(&:first).uniq.size == rows.size
  rows.to_h { |id,*fields| [id,fields] }
end

def codes(list)
  case list
  when "?" then nil
  when "-" then []
  else list.split(",")
  end
end

cases = load_rows("../reconstruction-100/cases.psv")
challenges = load_rows("../reconstruction-100/challenges.psv", header: false)
context = load_rows("context.psv")
abort "sample changed" unless cases.keys == context.keys && cases.size == 100 && challenges.size == 65
inputs = cases.map do |id,fields|
  choice, other, audit, cues, stated, routes, alt, question = fields
  signal,basis,detail,criterion,origin,values = context.fetch(id)
  opts = [[choice,routes],[other.delete_prefix("?"),alt]]
  opts << challenges[id] if challenges.key?(id)
  abort "invalid evidence #{id}" unless context[id].length == 6 && context[id].none?(&:empty?) &&
    %w[passage test].include?(origin) && values.size == opts.size && fields.size == 8
  menu = opts.zip(values.chars).map do |(name,rs),value|
    {name:name,routes:codes(rs),value:{"y"=>true,"n"=>false,"?"=>nil}.fetch(value)}
  end
  {id:id,account:audit,cues:codes(cues),stated:codes(stated),observed:choice,options:menu,
   pressure:criterion, clue:{signal:signal,basis:basis,detail:detail,source:id}}
end
stdout,status = Open3.capture2("lake","env","lean","--run","studies/motives-100/Run.lean",
  chdir:"../..",stdin_data:inputs.map(&:to_json).join("\n")+"\n")
abort stdout unless status.success?
results = stdout.lines.map { |line| JSON.parse(line) }
abort "row mismatch" unless results.map { |r| r["id"] } == cases.keys
critics = File.readlines("critique.jsonl").map { |line| JSON.parse(line) }
abort "model row mismatch" unless critics.map { |r| r["id"] } == cases.keys

def display(code)
  code.gsub(/([a-z])([A-Z])/, '\1 \2').downcase
end

def links(paths)
  paths.map { |p| p.values_at("route","goal","motive").map { |k| display(k) }.join(" → ") }.join(" / ")
end

def names(list, ids)
  list.map { |a| ids.fetch(a) }.join(" + ")
end

def orders(predictions, ids)
  predictions.values_at("motiveOnly","motiveFirst","pressureFirst").map { |s| names(s,ids) }.join(" / ")
end

def summarize(s)
  return "No usable clue" unless s
  return "Favors a rival" if s["fit"] == "conflict"
  return "Missing route" unless s["hasPath"]
  return "Unverified intermediate objective" if s["supported"].empty?
  "Both links have a clue"
end

def priority(p,a)
  case [p["motiveFirst"].include?(a),p["pressureFirst"].include?(a)]
  when [true,true] then "both"
  when [true,false] then "motive first only"
  when [false,true] then "pressure first only"
  else "neither"
  end
end

rows = inputs.zip(results,critics).map do |i,r,critic|
  a = i[:observed]
  id = i[:id]
  s = r.fetch("scenarios").first
  cue = i[:clue]
  m = r.fetch("signalCandidates").fetch(0)
  abort "review mismatch #{id}" unless critic["motive"] == m && %w[cue unclear against].include?(critic["verdict"]) &&
    !critic.fetch("challenge").empty? && r["scenarios"].size <= 1 && r["signalCandidates"].size == 1
  ids = i[:options].map { |o| o[:name] }.zip(%w[A B C]).to_h
  menu = ids.map { |k,v| "#{v} = #{k}" }.join(" · ")
  proposed = cases.fetch(id)[1].start_with?("?") ? "B proposed" : "B named in source"
  rating = summarize(s)
  stages = s ? s["through"].select { |g| s["supported"].any? { |p| p["goal"] == g["goal"] } } : []
  p = s && s["predictions"]
  different = stages.any? { |g| g["predictions"]["motiveOnly"] != p["motiveOnly"] }
  unique = stages.any? { |g| g["predictions"]["motiveOnly"] == [a] }
  eligible = s && !s["supported"].empty?
  lines = ["### #{id} · #{a}", "", i[:account], "", "#{menu} (#{proposed}).", "",
    "- Proposed motive — **#{display(m)}**. #{cue[:detail]} (#{cue[:basis]})",
    "- **#{rating}.**"]
  immediate = r["immediate"].map do |d|
    "#{display(d["goal"])} → #{names(d["prediction"],ids)}"
  end
  lines.insert(-3, "- Source-linked objectives — #{immediate.join(" / ")}.") unless immediate.empty?
  if s
    if eligible
      lines[-1] += " #{links(s["supported"])}."
    elsif s["hasPath"]
      lines[-1] += " Possible only — #{links(s["routes"].first["via"])}."
    end
    origin = context[id][4] == "test" ? "hypothetical" : "passage suggests this"
    lines << "- Pressure — #{i[:pressure]} (#{origin})."
    lines << "- Broad motive — #{orders(p,ids)}. The observed choice is possible under #{ {"both"=>"both orders", "neither"=>"neither order", "motive first only"=>"motive first only", "pressure first only"=>"pressure first only"}.fetch(priority(p,a)) }."
    stages.each do |g|
      lines << "- Through #{display(g["goal"])} — #{orders(g["predictions"],ids)}."
    end
  else
    lines[-1] += " The proposed motive remains hypothetical. No priority comparison was credited."
  end
  lines << "- Challenge — #{cases[id].last}"
  lines << "- Phi-4 (#{critic["verdict"]}) — #{critic["challenge"]}"
  {rating:rating, eligible:eligible, basis:cue[:basis], fit:s && s["fit"], different:different, unique:unique,
   priority:p && priority(p,a), verdict:critic["verdict"], body:lines.join("\n")}
end

report = <<~MD
  # Deeper motives in the 100 decisions

  [Method and examples](README.md) · [Context and pressure coding](context.psv) · [Machine-readable replay](traces.jsonl) · [Earlier source reviews](../reconstruction-100/LEDGER.md)

  A is the observed action. B is the original comparison. C, where present, is a proposed third option. Each line of results lists survivors in three runs separated by slashes. The first uses the motive alone. The second uses the motive before the competing pressure. The third reverses that order. A plus sign indicates a tie or unresolved alternative. “Through” restricts the motive to a source-linked immediate objective. Survival means possible under the coded assumptions, including at least one completion of missing values.

  Shared clues do double duty and count as one observation. Additional clues are distinct details within the same account. Both remain interpretive. The Phi-4 line is an unverified model critique, including its mistakes.

  #{rows.map { |r| r[:body] }.join("\n\n")}
MD
supported = rows.select { |r| r[:eligible] }
stats = {
  dispositions:rows.map { |r| r[:rating] }.tally,
  supported_by_basis:supported.map { |r| r[:basis] }.tally,
  broad_fit:supported.map { |r| r[:fit] }.tally,
  surviving_priorities:supported.map { |r| r[:priority] }.tally,
  narrowing_with_objective:supported.count { |r| r[:different] },
  unique_with_objective:supported.count { |r| r[:unique] },
  model:rows.map { |r| r[:verdict] }.tally
}
puts JSON.pretty_generate(stats)
{"LEDGER.md"=>report,"traces.jsonl"=>stdout,"counts.json"=>JSON.pretty_generate(stats)+"\n"}.each do |file,content|
  case ARGV
  when [] then abort "stale #{file}" unless File.read(file) == content
  when ["--write"] then File.write(file,content)
  else abort "usage: ruby study.rb [--write]"
  end
end
