; Read-only preflight. In Virtuoso CIW load this file, then call bias2chInspect().
; Prints live symbol pins (case-sensitive) and analogLib/vcvs simulator metadata.
; No instances, views, terminals, or other database objects are created or saved.
procedure(bias2chReadMaster(lib cell expected)
  let((cv names missing extra)
    unless(ddGetObj(lib cell "symbol")
      error("Missing symbol %s/%s\n" lib cell)
    )
    cv = dbOpenCellViewByType(lib cell "symbol" "" "r")
    unless(cv error("Cannot read %s/%s/symbol\n" lib cell))
    names = foreach(mapcar term cv~>terminals term~>name)
    printf("%s/%s/symbol terminals %L\n" lib cell names)
    dbClose(cv)
    when(expected
      missing = setof(s expected null(member(s names)))
      extra = setof(s names null(member(s expected)))
      when(missing || extra
        error("%s/%s terminal mismatch. Missing %L, additional %L. Resolve using the actual schematic.\n" lib cell missing extra)
      )
    )
    names
  )
)
procedure(bias2chInspect()
  let((lib expected base)
    lib = "bias_voltage_dac"
    when(ddGetObj(lib "bias2ch_top_n65")
      printf("The cell bias2ch_top_n65 already exists. Inspect its connections in the editor.\n")
    )
    expected = list("Vu" "Vl" "Vout" "VDD" "VSS" "rst")
    for(i 0 3
      foreach(p list("en_l" "en_u")
        expected = cons(sprintf(nil "%s%d" p i) expected)
        expected = cons(sprintf(nil "%s%d_b" p i) expected)
      )
    )
    bias2chReadMaster(lib "cdac_3b_n65_seg21_mosrst_nov08" expected)
    bias2chReadMaster(lib "gate_bias_hold_1ch_n65"
      list("VIN" "VH" "VDD" "VSS" "sample" "sample_b"))
    bias2chReadMaster("analogLib" "vcvs" nil)
    base = cdfGetBaseCellCDF(ddGetObj("analogLib" "vcvs"))
    when(base
      printf("analogLib/vcvs CDF parameter names %L\n" base~>parameters~>name)
      when(base~>simInfo~>spectre
        printf("analogLib/vcvs Spectre terminal order %L\n" base~>simInfo~>spectre~>termOrder)
      )
    )
    printf("Read-only inspection complete. Verify vcvs polarity and unity gain in the schematic and emitted Spectre netlist.\n")
    t
  )
)

