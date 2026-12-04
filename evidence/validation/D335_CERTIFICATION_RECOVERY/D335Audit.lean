import Next.TreeEncodingPolynomialParityPacket
import D335AuditCore

universe u
open FixedCore FixedCore.TreeEncoding
def d335Contract : Prop :=
  ∀ {V : Type u} [Fintype V] {G : SimpleGraph V},
  G.IsTree → ∀ (c : V → ℕ) (u v : V), u ≠ v →
  ParityPacket.trigger (Fintype.card V) (positiveDemandSites c).card 0 ≤ c u →
  ParityPacket.trigger (Fintype.card V) (positiveDemandSites c).card 0 ≤ c v →
  GraphGraceful (leafExtension G c)

run_cmd do
  d335CheckDeclaration `FixedCore.TreeEncoding.poly_parity_packet_two_sites `d335Contract `Next.TreeEncodingPolynomialParityPacket
