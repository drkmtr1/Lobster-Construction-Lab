import Next.TreeEncodingPolynomialParityPacket
import AuditCore

universe u
open FixedCore FixedCore.TreeEncoding

def d334TwoSiteContract : Prop :=
  ∀ {V : Type u} [Fintype V] {G : SimpleGraph V},
    G.IsTree → ∀ (c : V → ℕ) (u v : V), u ≠ v →
    ParityPacket.trigger (Fintype.card V) (positiveDemandSites c).card 0 ≤ c u →
    ParityPacket.trigger (Fintype.card V) (positiveDemandSites c).card 0 ≤ c v →
    GraphGraceful (leafExtension G c)

run_cmd d334CheckDeclaration
  `FixedCore.TreeEncoding.poly_parity_packet_two_sites `d334TwoSiteContract
