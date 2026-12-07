set -e
cd "$(dirname "$0")/.."   # run from cad/verticalbuddy, where out/ is
mkdir -p out/steps
ALL="Faceplate,Display,Plate,Spacer,Load cell,HX711,Rear bolts,PN532,SHT31,Cap F,Cap R,Side plate L,Side plate R,Wire NFC,Wire HX,Wire SHT,Wire CELL"
h(){ echo "$ALL" | tr ',' '\n' | grep -vxF -f <(echo "$1" | tr ',' '\n') | paste -sd,; }
r(){ HIDE="$(h "$2")" CAPTION="$3" python3 src/render_steps.py out/steps/$1.png $4 $5; }
r s1_base "" "Step 1: base fused with the body, open top" 30 50 &
r s2_boards "HX711,SHT31,Wire HX,Wire SHT,Wire NFC" "Step 2: HX711, SHT31 and wires laid into the lanes" 30 50
wait
r s3_cell "HX711,SHT31,Wire HX,Wire SHT,Wire NFC,Wire CELL,Load cell,Rear bolts" "Step 3: load cell and its four bolts" 30 50 &
r s4_caps "HX711,SHT31,Wire HX,Wire SHT,Wire NFC,Wire CELL,Load cell,Rear bolts,Cap F,Cap R" "Step 4: caps on" 30 40
wait
r s5_plates "HX711,SHT31,Wire HX,Wire SHT,Wire NFC,Wire CELL,Load cell,Rear bolts,Cap F,Cap R,Side plate L,Side plate R,PN532" "Step 5: side plates and PN532 card" 40 25 &
r s6_final "HX711,SHT31,Wire HX,Wire SHT,Wire NFC,Wire CELL,Load cell,Rear bolts,Cap F,Cap R,Side plate L,Side plate R,PN532,Plate,Spacer" "Step 6: sensing plate on spacers" 40 25
wait
r s7_display "HX711,SHT31,Wire HX,Wire SHT,Wire NFC,Wire CELL,Load cell,Rear bolts,Cap F,Cap R,Side plate L,Side plate R,PN532,Plate,Spacer,Faceplate,Display" "Step 7: display on its pegs and the faceplate" 20 20
echo done
