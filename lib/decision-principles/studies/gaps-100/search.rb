require_relative "pins"
require_relative "menus"
require "open3"

def codes(list)
  case list
  when "?" then nil
  when "-" then []
  else list.split(",")
  end
end

def readings(row, replies)
  options = ordered(row.fetch(:labels))
  raw = replies.map.with_index do |r,index|
    abort "proposal key or order mismatch" unless r["id"] == row[:id] &&
      r["order"] == (index.zero? ? options : options.reverse)
    begin
      data = JSON.parse(r.fetch("raw"))
      data.is_a?(Hash) ? data : {"invalid"=>nil}
    rescue JSON::ParserError
      {"invalid"=>nil}
    end
  end
  proposals = []
  review = {}
  (raw[0].keys | raw[1].keys).sort.each do |key|
    x,y = raw.map { |rs| rs[key] }
    review[key] = if !catalog.key?(key)
      "unknown key or malformed reply"
    elsif ![x,y].all? { |v| v.is_a?(String) && v.match?(/\A[YN?]+\z/) && v.size == options.size }
      "missing or invalid values"
    elsif x != y.reverse
      "order mismatch"
    elsif !x.include?("Y") || !x.include?("N")
      "no definite difference"
    else
      proposals << [key,options.zip(x.chars.map { |v| {"Y"=>true,"N"=>false,"?"=>nil}.fetch(v) })]
      "replay"
    end
  end
  [proposals,review]
end

def search(rows, path, changes = {}, interaction = {})
  replies = File.readlines(path).map { |l| JSON.parse(l) }
  abort "expected two proposals per menu" unless replies.length == 2*rows.length
  inputs = rows.map.with_index do |r,i|
    id,a,b,audit,cues,stated,rs,other = r.fetch(:fields)
    opts = [[a,codes(rs)],[b.delete_prefix("?"),codes(other)]]
    opts << [r[:extra][0],codes(r[:extra][1])] if r[:extra]
    if changes.key?(id)
      target,route = changes.fetch(id)
      rival = opts.find { |name,_| name == target }
      abort "invalid stress change" unless rival && target != a && !rival.last.include?(route)
      rival.last << route
    end
    probes,review = readings(r,replies[2*i,2])
    if interaction.key?(id)
      modes = interaction.fetch(id).fetch(0)
      abort "bad channel count" unless modes.size == opts.size
      values = modes.chars.map { |c| {"T"=>true,"R"=>false,"A"=>false,"?"=>nil}.fetch(c) }
      probes << ["sharedPlace",r[:labels].zip(values)]
    end
    r[:review] = review
    r[:probes] = probes
    {id:id,account:audit,cues:codes(cues),stated:codes(stated),options:opts,
     probes:probes,observed:a}
  end
  raw,status = Open3.capture2("lake","env","lean","--run","studies/gaps-100/Run.lean",
              chdir:"../..",stdin_data:inputs.map(&:to_json).join("\n")+"\n")
  abort raw unless status.success?
  records = raw.lines.map { |l| JSON.parse(l) }
  abort "wrong rows" unless records.map { |r| r["id"] } == rows.map { |r| r[:id] }
  rows.zip(records) do |r,rec|
    r[:searches] = rec.fetch("searches")
    r[:trace] = rec.merge("split"=>r[:split],"probes"=>r[:probes],"audit"=>r[:review])
  end
  rows
end

def additional
  data_rows("additional.psv").drop(1).map do |id,a,b,first,second,note|
    {id:id,split:"additional",labels:[a,b],fields:[id,a,b,note,"-","-","-","-"],
     expected:[codes(first),codes(second)],note:note}
  end
end
