require_relative "menus"
require "net/http"
model = "phi4:latest"
digest = "ac896e5b8b34a1f4efa7b14d7520725140d5512484457fab45d2a4ea14c69dba"
base = "http://localhost:11434/api/"
tags = JSON.parse(Net::HTTP.get(URI(base+"tags"))).fetch("models")
abort "model changed" unless tags.any? { |m| m["name"] == model && m["digest"] == digest }
prompt = <<~TEXT
  Compare anonymous options, without guessing which anyone chose. Find at most three CLEAR differences in the list below. For each selected feature output one letter per option in the given order: Y if the option provides it, N if it does not, ? if unclear. Include only features with both Y and N. Do not infer preferences. Return a JSON object mapping feature codes directly to strings like "YN" (two options) or "YNN" (three). Use {} when unclear. No prose.
  #{catalog.map { |code,(what,*)| "#{code}: #{what}" }.join("\n")}
TEXT
inputs = ARGV.empty? ? episodes : JSON.parse(File.read(ARGV.fetch(0)),symbolize_names:true)
STDOUT.sync = true
inputs.each do |row|
  list = ordered(row.fetch(:labels))
  [list,list.reverse].each do |options|
    body = prompt + options.each_with_index.map { |a,k| "Option #{k+1}: #{a}" }.join("\n")
    request = {model:model, stream:false, format:"json",prompt:body,
               options:{temperature:0,seed:42,num_predict:120,num_ctx:2048}}
    result = Net::HTTP.post(URI(base+"generate"),request.to_json,"Content-Type"=>"application/json")
    abort result.body unless result.is_a?(Net::HTTPSuccess)
    raw=JSON.parse(result.body).fetch("response")
    puts({id:row.fetch(:id),order:options,raw:raw}.to_json)
  end
end
