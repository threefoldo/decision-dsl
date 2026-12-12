require "json"
require "digest"
Dir.chdir(__dir__)
def data_rows(path)
  File.readlines(path, chomp:true).map { |line| line.split("|") }
end
def episodes
  extra = data_rows("../reconstruction-100/challenges.psv").to_h { |id,*fields| [id,fields] }
  data_rows("../reconstruction-100/cases.psv").drop(1).map.with_index do |fields,k|
    id,a,b = fields
    labels = [a,b.delete_prefix("?")]
    labels << extra[id][0] if extra.key?(id)
    abort "duplicate options" unless labels.uniq == labels
    {id:id, split:(k % 3 == 2 ? "replay" : "discovery"), labels:labels, fields:fields, extra:extra[id]}
  end
end
def catalog
  data_rows("mechanisms.psv").drop(1).to_h { |key,*details| [key,details] }
end
def ordered(options)
  options.sort_by { |a| Digest::SHA256.hexdigest(a) }
end
