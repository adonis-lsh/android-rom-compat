if [[ ${WIDE_PANEL:-0} = 1 ]];then w=1280;h=800
elif [[ ${SMALL_PANEL:-0} = 1 ]];then w=640;h=400
else w=800;h=1280
fi
