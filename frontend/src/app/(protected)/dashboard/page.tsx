
import DashboardView from "@/components/dashboard/dashboard-view";

// This route intentionally waits for client-side
// authentication before rendering protected content.
export const instant = false;

export default function DashboardPage() {
  return <DashboardView />;
}
