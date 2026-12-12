# Read the fixed prefix of the verified ConvoKit archive. Only the scoring command reads vote labels.
require 'json'
require 'digest'
require 'open3'
require 'csv'

mode, archive = ARGV
abort 'usage: ruby afd.rb (mask|score) archive.zip' unless %w[mask score].include?(mode) && archive
expected_sha = '7a87283e217ad4da6e69688a0205da517f0765f76a7fd402009016d2b3b35035'
abort 'unexpected archive' unless Digest::SHA256.file(archive).hexdigest == expected_sha

# Drop complete clauses that contain overt recommendations, wiki action shortcuts or vote instructions.
# A substantive assessment such as "non-notable" is intentionally available.
action = /\b(?:keep\w*|kept|delet\w*|remov\w*|retain\w*|merg\w*|redir\w*|speedy|userfy|draftify|transwiki|withdraw\w*|withdrew|move|moving|moved|restore\w*|survive\w*|per nom\w*|per above|as above|agreed?|concur\w*|no consensus)\b|WP:(?:CSD|SNOW|PROD|AFD)/i
counts = Hash.new(0)
selected = []
IO.popen(['unzip', '-p', archive, 'wiki-articles-for-deletion-corpus/utterances.jsonl']) do |io|
  io.each_line do |line|
    row = JSON.parse(line)
    thread = Integer(row.fetch('conversation_id'))
    break if thread > 100000011
    next unless thread >= 100000002 && row.fetch('meta').fetch('type') == 'vote' && counts[thread] < 2
    counts[thread] += 1
    selected << row
  end
end
abort 'empty or unexpected selection' unless counts.keys.sort == (100000002..100000011).to_a

if mode == 'mask'
  selected.each do |row|
    raw = row.fetch('text').gsub(/\*VOTE\b/i, '').strip
    clauses = raw.split(/[.!?;\n]+/).reject { |s| s.match?(action) }
    puts [row['id'], row['conversation_id'], clauses.join('. ').strip].join("\t")
  end
else
  root = File.expand_path('../..', __dir__)
  stdout, status = Open3.capture2('lake', 'env', 'lean', '--run', 'studies/cross-dataset-v1/AfD.lean', chdir: root)
  abort 'Lean replay failed' unless status.success?
  guesses = stdout.lines.map { |s| s.strip.split("\t") }
  abort 'incomplete or reordered annotations' unless guesses.map(&:first) == selected.map { |r| r['id'] }
  puts CSV.generate_line(%w[id discussion prediction recorded disposition], col_sep: "\t")
  selected.zip(guesses) do |row, (_, guess)|
    label = row.fetch('meta').fetch('label')
    result = guess == 'open' ? 'open' : guess == label ? 'match' : 'mismatch'
    puts CSV.generate_line([row['id'], row['conversation_id'], guess, label, result], col_sep: "\t")
  end
end
