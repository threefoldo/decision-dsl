require "json"
require "open3"

Dir.chdir(__dir__)
def run(*args)
  out, status = Open3.capture2("lake", "env", "lean", *args, chdir: "../..")
  abort out unless status.success?
  out
end
path = "studies/reconstruction-100"
run("#{path}/Checks.lean")
raw = run("--run", "#{path}/Run.lean", "#{path}/cases.psv", "#{path}/challenges.psv")
results = raw.lines.map { |l| JSON.parse(l) }
reviews = File.readlines("review.psv", chomp:true).map { |l| l.split("|",2) }
second = File.readlines("second.jsonl").map { |l| JSON.parse(l) }
cases = File.readlines("cases.psv", chomp:true).drop(1).map { |l| l.split("|") }
ids = cases.map(&:first)
abort "id mismatch" unless ids.uniq.size == 100 && ids.size == 100 && ids == reviews.map(&:first) &&
  ids == results.map { |r| r.fetch("id") } && ids == second.map { |r| r.fetch("id") }
probes = File.readlines("challenges.psv").map { |l| l.split("|").first }
abort "challenge mismatch" unless probes == results.select { |r| r["challenge"] }.map { |r| r["id"] }
rows = cases.each_with_index.map do |fields,i|
  id,choice,other,audit,cues,stated,routes,alt,probe = fields
  abort id unless fields.size == 9 && fields.none?(&:empty?) && probe.include?("?") && !reviews[i].last.empty?
  readings,leaders = results[i].values_at("readings","leaders")
  grade = leaders.empty? ? "open" : readings.find { |r| r["end"] == leaders.first }.fetch("grade")
  support = stated != "-" ? "stated" : cues != "-" ? "context" : "unknown"
  model = second[i]
  abort id unless %w[stated context unknown].include?(model["grade"]) &&
    %w[reason rival].all? { |k| model.fetch(k).is_a?(String) && !model[k].empty? }
  pending = readings.select { |r| r["support"] != "unknown" && r["grade"] == "unknown" }
  unsupported = readings.select { |r| r["fit"] == "single" && r["support"] == "unknown" }
  assumed = other.start_with?("?")
  issue = if alt == "?" then "comparison missing"
    elsif support == "unknown" then "no independent cue"
    elsif grade == "open" then "no distinguishing route"
    elsif leaders.length > 1 then "several ends"
    else "one leading end" end
  challenge = results[i]["challenge"]
  extra = if challenge
    still = challenge["stillUnique"]
    "- Third option — #{challenge["alternative"]}. " +
      (still.empty? ? "No original leading end uniquely selects the observed action." :
       "Still unique on "+still.join(", ")+".") +
      (challenge["narrowed"].empty? ? "" : " Shared with the third option on "+challenge["narrowed"].join(", ")+".")
  end
  detail = <<~MD
    ### #{id} · #{choice} / #{other.delete_prefix("?")}#{assumed ? " (proposed contrast)" : ""}

    #{audit}

    **#{grade.capitalize}#{leaders.empty? ? "" : " · "+leaders.join(", ")}** — #{reviews[i].last}

    - The coded evidence is #{support} (cues `#{cues}`, attributed ends `#{stated}`). The proposed routes are `#{routes}` versus `#{alt}`.
    - #{pending.empty? ? "No additional supported end remains unresolved." : "Supported but inconclusive: "+pending.map { |r| r["end"] }.join(", ")+"."} #{unsupported.empty? ? "" : "Unsupported ends fitting just the choice include "+unsupported.map { |r| r["end"] }.join(", ")+"."}
    - #{probe}
    #{extra ? extra + "\n" : ""}- Second reading (#{model["grade"]}#{model["grade"] == support ? "" : ", grade differs"}) — #{model["reason"]}

  MD
  {id:id, group:id.length == 5 ? "HappyDB" : "AfD", grade:grade, assumed:assumed, issue:issue,
   disagreement:model["grade"] != support, unsupported:!unsupported.empty?,
   open_fit:grade == "open" && readings.any? { |r| r["fit"] == "single" }, detail:detail}
end
def summarize(rows, key)
  rows.map { |r| r[key] }.tally
end
def report(rows,name)
  counts = summarize(rows,:grade)
  [name,rows.size,*%w[stated context open].map { |k| counts.fetch(k,0) },
   rows.count { |r| r[:disagreement] }].join(" | ")
end
header = <<~MD
  # Reviewed reconstructions

  [Method and limits](README.md) · [All forward predictions](traces.jsonl) · [Second readings and rivals](second.jsonl)

  Source | Cases | Stated or argued | Contextual | Open | Evidence grade differs from second reader
  ---|---:|---:|---:|---:|---:
  #{report(rows,"Total")}
  #{rows.group_by { |r| r[:group] }.map { |name,rs| report(rs,name) }.join("\n")}
  #{report(rows.reject { |r| r[:assumed] },"Source contrast")}
  #{report(rows.select { |r| r[:assumed] },"Proposed contrast")}

  #{summarize(rows,:issue).map { |issue,count| "#{issue.capitalize} (#{count})" }.join(" · ")}.

  #{rows.count { |r| r[:unsupported] }} cases have a uniquely fitting but unsupported end. #{rows.count { |r| r[:open_fit] }} open cases have at least one single-option prediction before the evidence and completeness checks.

  Adding an analyst-proposed third option preserves at least one unique leading end in #{results.count { |r| r["challenge"] && !r["challenge"]["stillUnique"].empty? }} of #{probes.length} challenged cases. In the rest, the original leading ends narrow the expanded menu but leave a tie.

  Results compare two modeled alternatives. A stated end is a purpose or argument as coded by the reviewer. A contextual end is inferred. Open means no supported distinction under this comparison. A dash marks an empty list and a question mark marks missing routes. A proposed contrast is conditional throughout. The model grade is compared with the source coding before testing the contrast. Even matching grades can refer to different motives.

MD
puts header
{"LEDGER.md" => header + rows.map { |r| r[:detail].lines.map(&:rstrip).join("\n") }.join("\n").rstrip+"\n",
 "traces.jsonl" => raw}.each do |name,data|
  if ARGV.empty?
    abort "stale #{name}" unless File.read(name) == data
  elsif ARGV == ["--write"]
    File.write(name,data)
  else
    abort "usage: ruby study.rb [--write]"
  end
end
