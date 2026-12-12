require_relative "search"

def summarize_criterion(c)
  if c["proposed"]
    c["proposed"]["name"]
  else
    c.fetch("pathway").values_at("goal","motive").join(" → ")
  end
end

rows = search(episodes,"proposals.jsonl")
more = search(additional,"additional-proposals.jsonl")
reviews = data_rows("review.psv").drop(1)
index = reviews.to_h { |id,key,status,reason| [[id,key],[status,reason]] }
abort "review mismatch" unless index.size == reviews.size &&
  rows.flat_map { |r| r[:probes].map { |key,_| [r[:id],key] } }.sort == index.keys.sort
abort "wrong study inputs" unless rows.length == 100 && more.length == 20 &&
  (rows+more).map { |r| r[:id] }.uniq.size == 120
rules = Hash.new { |h,k| h[k] = {"discovery"=>{}, "replay"=>{}} }
rows.each do |r|
  r[:searches].each do |s|
    next unless s["state"] == "tied"
    s["tests"].each do |t|
      name = summarize_criterion(t["criterion"])
      if t["criterion"]["proposed"]
        next unless index.fetch([r[:id],name])[0] == "plausible"
      end
      key = [s.fetch("objective"),name].join(" / ")
      rules[key][r[:split]][r[:id]] = t.fetch("check")
    end
  end
end
def winners(result)
  result.select { |_,status|status=="separates" }.keys
end
selected = rules.select { |_,rs| winners(rs.fetch("discovery")).size >= 2 }
def groups(scores)
  scores.group_by { |_,v|v }.map { |v,entries| "#{v} #{entries.map(&:first).join(', ')}" }.join(" · ")
end
def counts(rows)
  rows.map do |r|
    phases = r[:searches].map { |s| s["state"] }
    phases.include?("tied") ? "tied" : phases.join(",")
  end.tally
end
puts counts(rows)
puts "Screened #{rules.size} objective/criterion pairs, #{selected.size} recurring"
selected.sort.each { |k,rs| puts [k,groups(rs["discovery"]),groups(rs["replay"])].join(" | ") }
puts reviews.map { |r|r[2] }.tally

changes = data_rows("stress.psv").drop(1).to_h { |id,option,route,_| [id,[option,route]] }
changed = search(episodes,"proposals.jsonl",changes).to_h { |r| [r[:id],r] }
transfers = selected.flat_map do |key,rs|
  objective,criterion = key.split(" / ")
  winners(rs["replay"]).map do |id|
    abort "missing stress input" unless changes.key?(id)
    baseline = rows.find { |r|r[:id]==id }[:searches].find { |x|x["objective"]==objective }
    test = baseline["tests"].find { |x|summarize_criterion(x["criterion"])==criterion }
    target,route = changes.fetch(id)
    counter = test.fetch("challenges").find { |v| v["rival"]==target && v["added"]==route }
    abort "unreproduced challenge" unless counter
    s=changed.fetch(id)[:searches].find { |x|x["objective"]==objective }
    t=s["tests"].find { |x|summarize_criterion(x["criterion"])==criterion }
    abort "inconsistent counterfactual" unless counter["prediction"] == t["favor"]
    {key:key,id:id,after:t.fetch("check"),remaining:t.fetch("favor")}
  end
end
puts "stress results: #{transfers.map { |r|r[:after] }.tally}"

def more_results(rows)
  rows.map do |r|
    expected = r[:expected].each_with_index.flat_map { |ks,i| ks.map { |k| [k,i] } }
    proposed = r[:probes].map { |k,vs| [k,vs.to_h[r[:labels].first] ? 0 : 1] }
    {id:r[:id], options:r[:labels], expected:expected, proposed:proposed,
     agreed:expected & proposed, review:r[:note]}
  end
end
extra = more_results(more)
puts %i[expected proposed agreed].map { |k| [k,extra.sum { |r| r[k].length }] }.to_h
def display(code)
  code.to_s.gsub(/([a-z])([A-Z])/, '\1 \2').downcase
end

def options(names,labels)
  names.map { |a| %w[A B C].fetch(labels.index(a)) }.join("+")
end

def audit_row(r,index)
  id = r[:id]
  labels = r[:labels]
  parts = ["### #{id} · #{labels.first}","",r[:fields][3],"",
    labels.each_with_index.map { |a,k| "#{%w[A B C].fetch(k)} = #{a}" }.join(" · "),"",
    "B #{r[:fields][2].start_with?("?") ? 'proposed' : 'named in source'} · #{r[:split]}",""]
  r[:searches].each do |s|
    before = options(s["before"],labels)
    anchor = display(s["objective"] || "no sourced objective")
    parts << "- **#{anchor}** — #{display(s["state"])}, #{before}."
    next unless s["state"] == "tied"
    tests = s["tests"].select { |t|t["criterion"].key?("pathway") }
    hits = tests.select { |t|t["check"]=="separates" }
    rivals = tests.select { |t|t["check"]=="contradicts" }
    if hits.empty?
      parts << "  - No additional library path singles out A."
    else
      parts << "  - Would favor A — #{hits.map { |t| display(summarize_criterion(t["criterion"])) }.join(' / ')}."
      goal = display(hits.first["criterion"]["pathway"]["goal"])
      counter = hits.first.fetch("challenges").first
      if counter
        other = options([counter["rival"]],labels)
        after = options(counter.fetch("prediction"),labels)
        parts << "  - Test the assumption — Did #{goal} matter beforehand? Giving #{other} the same proposed route (`#{counter['added']}`) leaves #{after}. Check whether that route was realistic."
      end
    end
    unless rivals.empty?
      parts << "  - Favors another option — #{rivals.map { |t| display(summarize_criterion(t['criterion']))+' ('+options(t['favor'],labels)+')' }.join(' / ')}."
    end
  end
  r[:probes].each do |k,vs|
    status,reason = index.fetch([id,k])
    coding = labels.map { |l| {true=>"Y",false=>"N",nil=>"?"}.fetch(vs.to_h.fetch(l)) }.join
    parts << "- Model proposal · #{display(k)} (#{coding}) · #{status}. #{reason}"
    parts << "  - #{catalog.fetch(k)[2]}" if status=="plausible"
  end
  if r[:channel]
    test,assumption = r[:channel]
    parts << "- Separate contact test — #{assumption} If physical presence matters, #{options(test['favor'],labels)} survives. Without that preference the original connection comparison applies."
  end
  parts << "- Source review question — #{r[:fields].last}"
  parts.join("\n")
end

interaction = data_rows("interaction.psv").drop(1).to_h { |id,*fields| [id,fields] }
connection_ids = rows.select { |r|r[:searches].any? { |s| s["objective"]=="connection" } }.map { |r|r[:id] }
abort "interaction sample changed" unless interaction.keys == connection_ids
physical = search(episodes,"proposals.jsonl",{},interaction).filter_map do |r|
  next unless interaction.key?(r[:id])
  s = r[:searches].find { |probe| probe["objective"]=="connection" }
  test = s["tests"].find { |t|summarize_criterion(t["criterion"])=="sharedPlace" }
  original = rows.find { |x| x[:id]==r[:id] }
  original[:channel] = [test,interaction.fetch(r[:id]).last]
  {id:r[:id],split:r[:split],test:test}
end

ledger = <<~MD
  # Where the explanation stops

  [Protocol](PLAN.md) · [Findings](README.md) · [All predictions and rejections](traces.jsonl) · [Rule screen](RULES.md)

  A is the recorded choice. B is the initial contrast. C is always proposed. A plus sign means multiple survivors. Each objective comes from a previously coded cue or attributed reason. Multiple objectives are tested separately. A missing route blocks that particular comparison.

  “Would favor” means the additional end could select the action if valued and if the coding is complete. The arrow points from a possible immediate goal to a proposed deeper motive. Several motives may generate identical comparisons. No candidate is a verified intention. Reversing each preference is recorded in the traces. Model labels Y, N and ? indicate a proposed feature for each option in A, B, C order. Rejected proposals are retained for audit.

  #{rows.map { |r|audit_row(r,index) }.join("\n\n")}
MD
screen = <<~MD
  # Recurring conditional hypotheses

  A row means that among options serving the first objective, a preference for the second end could matter for the listed motive. This is a question for review. No premise was inferred from a successful selection.

  Discovery required unique selection on two distinct tied decisions with the same primary objective. Replay reports every occurrence of that same comparison in the other partition. A dash means the term did not occur on a tied menu with that objective. No empirical transfer is implied by an empty replay. Cases outside the baseline, conflicts and ties cannot count as successful selections.

  Primary objective / proposed end → motive | Discovery | Replay | Replay after rival change
  ---|---|---|---
  #{selected.sort.map { |k,rs| [display(k),groups(rs["discovery"]),groups(rs["replay"]),transfers.select { |t| t[:key]==k }.map { |t|t[:id]+" "+t[:after] }.join(", ")].map { |f| f.empty? ? "—" : f }.join(" | ") }.join("\n")}

  The stress test changes a single route on the rival in each replay case with a unique match. The descriptions in [stress.psv](stress.psv) explain the alternative premises. [Full search](rules.json)
MD
additional_ledger = <<~MD
  # Additional choices with explicit contrasts

  The reviewer coded clear differences after reading the source, before inspecting these model outputs. The model saw only the two paraphrased actions. Expected and proposed entries refer to advantages of option A or B. They describe opportunities. Whether the actor valued them is a separate question. The source keys are HappyDB IDs.

  #{extra.map do |x|
    names = lambda { |ks| ks.empty? ? "none" : ks.map { |k,n|display(k)+" ("+%w[A B].fetch(n)+")" }.join(", ") }
    "### #{x[:id]} · #{x[:options].join(' / ')}\n\n#{x[:review]}\n\n- Reviewer — #{names.call(x[:expected])}\n- Model — #{names.call(x[:proposed])}\n- Agreement — #{names.call(x[:agreed])}"
  end.join("\n\n")}
MD

tied = rows.select { |r|r[:searches].any? { |s|s["state"]=="tied" } }
def matches(tied, status)
  tied.select do |r|
    r[:searches].any? { |s| s["state"]=="tied" &&
      s["tests"].any? { |t|t["criterion"].key?("pathway") && t["check"]==status } }
  end.map { |r|r[:id] }
end
agree = matches(tied,"separates")
oppose = matches(tied,"contradicts")
stats = {decisions:counts(rows),library_separates:agree.length,library_contradicts:oppose.length,
  both:(agree&oppose).length,contact:physical.map { |r| r[:test]["check"] }.tally,model_reviews:reviews.map { |r|r[2] }.tally,
  rule_count:rules.length,flagged:selected.length,matched_replay:transfers.size,
  distinct_replay:transfers.map { |t|t[:id] }.uniq.size,
  matched_after_change:transfers.count { |t|t[:after]=="separates" },
  extra:%i[expected proposed agreed].to_h { |k|[k,extra.sum { |r|r[k].length }] }}
puts JSON.pretty_generate(stats)
files = {"counts.json"=>JSON.pretty_generate(stats)+"\n","LEDGER.md"=>ledger,
         "RULES.md"=>screen,"ADDITIONAL.md"=>additional_ledger,
         "rules.json"=>JSON.pretty_generate({all:rules.sort.to_h,flagged:selected.keys.sort,stress:transfers,contact:physical})+"\n",
         "traces.jsonl"=>(rows+more).map { |r|r[:trace].to_json+"\n" }.join}
files.each do |name,data|
  case ARGV
  when ["--write"] then File.write(name,data)
  when [] then abort "stale #{name}" unless File.read(name)==data
  else abort "usage: ruby study.rb [--write]"
  end
end
