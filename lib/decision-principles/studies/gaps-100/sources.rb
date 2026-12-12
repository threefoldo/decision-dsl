require "csv"
require "digest"
file = ARGV.fetch(0)
abort "source changed" unless Digest::SHA256.file(file).hexdigest ==
  "d2bf9b04838191bceeb2112e89ba5b65d9a587fc59d13e8d28944424d925730d"
people = {}
rows = CSV.read(file, headers:true)
previous = File.readlines(File.join(__dir__,"../reconstruction-100/cases.psv")).map { |l| l.split("|").first }
rows.each { |r| people[r["wid"]] = true if previous.include?(r["hmid"]) }
n = 0
selected = []
rows.each do |r|
  t = r["hm"].strip
  next unless (40000..65000).cover?(r["hmid"].to_i) && t.ascii_only? && t.size.between?(55,260)
  next if people[r["wid"]] || t.match?(/[\r\n]/)
  next unless t.match?(/\bI\b.*(instead of|rather than)/i)
  people[r["wid"]] = true
  puts [r["hmid"], t].join(" ")
  selected << r["hmid"]
  n += 1
  break if n == 50
end
chosen = File.readlines(File.join(__dir__,"additional.psv")).drop(1).map { |s|s.split("|").first }
# Use the same archive to locate the two separately selected interaction checks.
rows.each do |r|
  puts [r["hmid"], r["hm"].strip].join(" ") if %w[45651 110046].include?(r["hmid"])
end
abort "additional sample mismatch" unless chosen.uniq.size == 20 && (chosen - selected).empty?
