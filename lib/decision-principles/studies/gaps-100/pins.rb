require "digest"
require "json"
Dir.chdir(__dir__)
paths = %w[../../lean-toolchain ../../DecisionPrinciples/Evidence.lean ../../DecisionPrinciples/Motives.lean
  ../../DecisionPrinciples/ChoiceRules.lean ../../DecisionPrinciples/Foundations/Choice.lean
  ../reconstruction-100/cases.psv ../reconstruction-100/challenges.psv ../motives-100/traces.jsonl
  mechanisms.psv propose.rb menus.rb PLAN.md]
pins = paths.to_h { |p| [p,Digest::SHA256.file(p).hexdigest] }
if __FILE__ == $0 && !File.exist?("pins.json")
  File.write("pins.json",JSON.pretty_generate(pins)+"\n")
end
abort "pinned input changed" unless pins == JSON.parse(File.read("pins.json"))
