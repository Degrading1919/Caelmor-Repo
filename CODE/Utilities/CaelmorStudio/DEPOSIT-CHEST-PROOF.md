# Landing deposit chest proof investigation

The reported 72/73 result came from a stale Lowmark binary running against newer content. The old assertion was “Landing deposit chest unavailable before The True Line is complete.” It is present in the parent of commit cf3defb5. That commit implements the 24 December Director ruling to teach the deposit chest during The True Line and replaces the old assertion with two checks: the chest opens and gives items back during the tutorial, then becomes deposit-only at completion.

The current content defines **landing_deposit_chest** with **availability: duringAndAfterTutorial** and **withdraw: duringTutorial**. The current runtime evaluates that availability for the active tutorial, then independently evaluates the withdrawal policy. The current **ProofFoundation.cs** checks both phases. The stale default **.work/bin/LowmarkHost.dll** had been compiled before those assertion sources were updated. Supplying current content to that executable could not update its embedded checks.

For coordination with the gameplay thread, rebuild the host from current sources and select that executable explicitly when running the full proof. Keep the current two-phase assertions. A fresh .NET 8 build of the current host sources, with build outputs, layout and saves confined to a Studio verification fixture, passed **74/74 foundation assertions**, including both chest checks. No gameplay file or assertion was changed for this investigation.

Related sources in the checkout are **CODE/Prototypes/Lowmark/PROVISIONAL.md**, **CODE/Prototypes/Lowmark/Host/Progress.cs**, **CODE/Prototypes/Lowmark/Host/ProofFoundation.cs**, and **04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json**.
