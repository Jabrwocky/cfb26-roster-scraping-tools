#Requires AutoHotkey v2.0

; CFB 26 roster transcription prompt hotkeys.
; Each hotkey copies a position-specific prompt to the clipboard. The prompt
; tells the model which columns are visible in each screenshot segment and
; enforces a single TSV row output.


; Build and copy one standardized prompt.
; pos: displayed player position/group.
; screenshots: human-readable screenshot column descriptions.
; outputOrder: tab-delimited final field order used for field counting.
CopyPrompt(pos, screenshots, outputOrder) {
    ; Count expected TSV fields so the prompt can reject shifted or duplicated rows.
    fieldCount := StrSplit(outputOrder, "`t").Length

    prompt := "You are transcribing a single College Football player from screenshots.`n`n"
    prompt .= "This player is a " pos ".`n`n"
    prompt .= screenshots "`n"
    prompt .= "Rules:`n"
    prompt .= "- Use visual inspection only.`n"
    prompt .= "- Return exactly ONE row.`n"
    prompt .= "- Output TAB-SEPARATED VALUES, not commas.`n"
    prompt .= "- Do NOT include a header row.`n"
    prompt .= "- Do NOT include explanations, notes, markdown, bullets, or code fences.`n"
    prompt .= "- If a value is unreadable, leave that cell blank.`n"
    prompt .= "- Preserve row integrity above all else.`n"
    prompt .= "- Some screenshots contain overlapping/duplicated columns from the prior screenshot.`n"
    prompt .= "- Duplicated columns are shown in both screenshot column lists and the output order only includes them once.`n"
    prompt .= "- When a duplicated column appears in multiple screenshots, use the value from the later/rightmost screenshot.`n"
    prompt .= "- Do NOT output duplicate values for overlapping columns.`n"
    prompt .= "- The final row must have exactly " fieldCount " tab-separated fields.`n`n"
    prompt .= "Output order:`n`n"
    prompt .= outputOrder "`n`n"
    prompt .= "Return only the TSV row."

    ; Place the completed prompt on the system clipboard for immediate paste.
    A_Clipboard := prompt
    ToolTip(pos " prompt copied")
    SetTimer(() => ToolTip(), -1000)
}

; F9: quarterback two-screenshot prompt.
F9::CopyPrompt(
    "QB",
    "Screenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tTHP`tSAC`n`nScreenshot B columns:`nMAC`tDAC`tRUN`tTUP`tBSK`tPAC`tCAR`tBCV`tJKM`tSPM`tBTK`tSFA`tTRK`tIBL`tSTA`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tTHP`tSAC`tMAC`tDAC`tRUN`tTUP`tBSK`tPAC`tCAR`tBCV`tJKM`tSPM`tBTK`tSFA`tTRK`tIBL`tSTA"
)

; F10: halfback three-screenshot prompt with overlap handling.
F10::CopyPrompt(
    "HB",
    "Screenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tCAR`tBCV`n`nScreenshot B columns:`nBTK`tTRK`tSFA`tSPM`tJKM`tCTH`tCIT`tSPC`tSRR`tMRR`tRLS`tPBK`tPBP`tPBF`tRBK`n`nScreenshot C columns:`nSRR`tMRR`tRLS`tPBK`tPBP`tPBF`tRBK`tRBP`tRBF`tLBK`tIBL`tRET`tSTA`tTGH`tINJ`n`nOverlap note:`nScreenshot C begins by repeating these Screenshot B columns: SRR, MRR, RLS, PBK, PBP, PBF, RBK. Include them once only, using Screenshot C if different.`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tCAR`tBCV`tBTK`tTRK`tSFA`tSPM`tJKM`tCTH`tCIT`tSPC`tSRR`tMRR`tRLS`tPBK`tPBP`tPBF`tRBK`tRBP`tRBF`tLBK`tIBL`tRET`tSTA`tTGH`tINJ"
)

; F11: wide receiver three-screenshot prompt with overlap handling.
F11::CopyPrompt(
    "WR",
    "Screenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tCTH`tCIT`n`nScreenshot B columns:`nSPC`tSRR`tMRR`tDRR`tRLS`tJMP`tCAR`tBCV`tBTK`tTRK`tSFA`tSPM`tJKM`tRBK`tIBL`n`nScreenshot C columns:`nRLS`tJMP`tCAR`tBCV`tBTK`tTRK`tSFA`tSPM`tJKM`tRBK`tIBL`tRET`tSTA`tTGH`tINJ`n`nOverlap note:`nScreenshot C begins by repeating these Screenshot B columns: RLS, JMP, CAR, BCV, BTK, TRK, SFA, SPM, JKM, RBK, IBL. Include them once only, using Screenshot C if different.`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tCTH`tCIT`tSPC`tSRR`tMRR`tDRR`tRLS`tJMP`tCAR`tBCV`tBTK`tTRK`tSFA`tSPM`tJKM`tRBK`tIBL`tRET`tSTA`tTGH`tINJ"
)

; F12: tight end three-screenshot prompt with overlap handling.
F12::CopyPrompt(
    "TE",
    "Screenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tCTH`tCIT`n`nScreenshot B columns:`nSPC`tSRR`tMRR`tDRR`tRLS`tPBK`tPBP`tPBF`tRBK`tRBP`tRBF`tLBK`tIBL`tCAR`tBTK`n`nScreenshot C columns:`nRBK`tRBP`tRBF`tLBK`tIBL`tCAR`tBTK`tTRK`tSFA`tSPM`tJKM`tJMP`tSTA`tTGH`tINJ`n`nOverlap note:`nScreenshot C begins by repeating these Screenshot B columns: RBK, RBP, RBF, LBK, IBL, CAR, BTK. Include them once only, using Screenshot C if different.`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tCTH`tCIT`tSPC`tSRR`tMRR`tDRR`tRLS`tPBK`tPBP`tPBF`tRBK`tRBP`tRBF`tLBK`tIBL`tCAR`tBTK`tTRK`tSFA`tSPM`tJKM`tJMP`tSTA`tTGH`tINJ"
)

; ctrl + F9: quarterback two-screenshot prompt.
^F9::CopyPrompt(
    "EDGE",
    "Screenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tPRC`tPMV`n`nScreenshot B columns:`nPRC`tPMV`tFMV`tBSH`tTAK`tPOW`tPUR`tZCV`tMCV`tCTH`tJMP`tIBL`tSTA`tTGH`tINJ`n`nOverlap note:`nScreenshot B begins by repeating these Screenshot A columns: PRC, PMV. Include them once only, using Screenshot B if different.`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tPRC`tPMV`tFMV`tBSH`tTAK`tPOW`tPUR`tZCV`tMCV`tCTH`tJMP`tIBL`tSTA`tTGH`tINJ"
)

; ctrl + F10: halfback three-screenshot prompt with overlap handling.
^F10::CopyPrompt(
    "MIKE",
    "Screenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tPRC`tTAK`n`nScreenshot B columns:`nTAK`tPOW`tBSH`tPMV`tFMV`tPUR`tMCV`tZCV`tPRS`tCTH`tJMP`tIBL`tSTA`tTGH`tINJ`n`nOverlap note:`nScreenshot B begins by repeating Screenshot A column: TAK. Include it once only, using Screenshot B if different.`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tPRC`tTAK`tPOW`tBSH`tPMV`tFMV`tPUR`tMCV`tZCV`tPRS`tCTH`tJMP`tIBL`tSTA`tTGH`tINJ"
)

; ctrl + F11: wide receiver three-screenshot prompt with overlap handling.
^F11::CopyPrompt(
    "DB",
    "This applies to CB, FS, or SS.`n`nScreenshot A columns:`nRS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tPRC`tMCV`n`nScreenshot B columns:`nZCV`tPRS`tCTH`tTAK`tPOW`tPUR`tBSH`tJMP`tCAR`tJKM`tSPM`tSFA`tTRK`tRET`tIBL`n`n",
    "RS`tName`tYear`tPOS`tOVR`tSPD`tACC`tAGI`tCOD`tSTR`tAWR`tPRC`tMCV`tZCV`tPRS`tCTH`tTAK`tPOW`tPUR`tBSH`tJMP`tCAR`tJKM`tSPM`tSFA`tTRK`tRET`tIBL"
)
