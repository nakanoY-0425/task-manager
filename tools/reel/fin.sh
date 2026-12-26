# fin.sh req base capdir out audio dur
rm -rf $3; python3 mkl.py $1 l_$3.json; node cap.js l_$3.json $3; p=$(python3 -c "print(round($6*30/4)/30)")
: > lo_$3.txt; for k in 0 1 2 3; do a=$(python3 -c "print($p*$k)"); b=$(python3 -c "print($p*($k+1) if $k<3 else $6)"); python3 comp.py $1 $2 $3 lut.npy o_$3_$k.mp4 $a $b & echo "file 'o_$3_$k.mp4'" >> lo_$3.txt; done; wait
ffmpeg -nostdin -v error -y -f concat -safe 0 -i lo_$3.txt -i $5 -map 0:v -map 1:a -c:v copy -af "volume=5.2dB,alimiter=limit=0.84:level=false" -c:a aac -b:a 192k -t $6 -movflags +faststart $4
