# Emits only the selected records for local review, in study order.
require "csv"
require "digest"
require "json"

root = ARGV.fetch(0)
happy = File.join(root, "personal-happydb-v1/original_hm.csv")
wiki = File.join(root, "collective-wikipedia-afd/wiki-articles-for-deletion-corpus.zip")
{
  happy => "d2bf9b04838191bceeb2112e89ba5b65d9a587fc59d13e8d28944424d925730d",
  wiki => "7a87283e217ad4da6e69688a0205da517f0765f76a7fd402009016d2b3b35035"
}.each { |path,sha| abort "changed file: #{path}" unless Digest::SHA256.file(path).hexdigest == sha }
cases = File.readlines(File.join(__dir__, "cases.psv"), chomp:true).drop(1).to_h do |l|
  id, choice = l.split("|")
  [id, choice]
end
people, speakers, threads, records = [], [], [], {}
CSV.foreach(happy, headers:true) do |row|
  id = row.fetch("hmid")
  next unless cases.key?(id)
  people << row.fetch("wid")
  records[id] = row.fetch("hm").strip
end
IO.popen(["unzip","-p",wiki,"wiki-articles-for-deletion-corpus/utterances.jsonl"]) do |io|
  io.each_line.take(5000).each do |line|
    row = JSON.parse(line)
    id = row.fetch("id")
    next unless cases.key?(id)
    label = row.fetch("meta").fetch("label")
    abort "choice mismatch #{id}" unless row["meta"]["type"] == "vote" && label == cases[id].downcase
    speakers << row.fetch("speaker")
    threads << row.fetch("conversation_id")
    records[id] = "Recommendation: #{label}. " + row.fetch("text")
  end
end
abort "unexpected sample" unless records.size == 100 && people.uniq.size == 80 &&
  speakers.uniq.size == 20 && threads.uniq.size == 20
cases.each_key { |id| puts [id,records.fetch(id)].to_json }
