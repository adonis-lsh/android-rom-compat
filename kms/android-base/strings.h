// Only used by the Pie property trie builder for dot-separated names.
#pragma once
#include <string>
#include <vector>
namespace android::base {
inline std::vector<std::string> Split(const std::string& name,const std::string& sep){
 std::vector<std::string> fields;
 size_t pos=0;
 for(;;){
  auto end=name.find_first_of(sep,pos);
  fields.push_back(name.substr(pos,end-pos));
  if(end==std::string::npos)return fields;
  pos=end+1;
 }
}
}
