"use client";

import Link from "next/link";
import Image from "next/image";
import { authStore } from "@/lib/auth_store";
import { Button } from "@/components/ui";
import { useAuth } from "@/hooks/useAuth";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

export default function NavBar() {
  const { logout } = useAuth();
  const router = useRouter();
  const [email, setEmail] = useState<string | null>(null);

  useEffect(() => {
    setEmail(authStore.get()?.user?.email ?? null);
  }, []);

  async function onLogout() {
    await logout();
    router.push("/login");
  }

  return (
    <header className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
        <Link href="/dashboard" className="flex items-center gap-3">
          <Image src="/logo.png" alt="HiDonor" width={36} height={36} />
          <span className="text-lg font-semibold text-slate-900">HiDonor</span>
        </Link>

        <nav className="flex items-center gap-3">
          <Link className="text-sm text-slate-700 hover:text-slate-900" href="/documents">
            Documents
          </Link>
          <Link className="text-sm text-slate-700 hover:text-slate-900" href="/donors">
            Donors
          </Link>
          <Link className="text-sm text-slate-700 hover:text-slate-900" href="/proposals">
            Proposals
          </Link>

          {email ? (
            <div className="flex items-center gap-2">
              <span className="hidden text-sm text-slate-600 sm:inline">{email}</span>
              <Button variant="secondary" onClick={onLogout}>
                Logout
              </Button>
            </div>
          ) : (
            <Link href="/login">
              <Button variant="secondary">Login</Button>
            </Link>
          )}
        </nav>
      </div>
    </header>
  );
}
