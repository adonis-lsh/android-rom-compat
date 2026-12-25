#include <property_info_serializer/property_info_serializer.h>
#include <iostream>
using namespace android::properties;
int main(){
 std::string data,error;
 if(!BuildTrie({{"hwservicemanager.","u:object_r:hwservicemanager_prop:s0","string",false}},
              "u:object_r:default_prop:s0","string",&data,&error))return 1;
 std::cout.write(data.data(),data.size());
}
