export type UserRole = "admin" | "member";

export interface UserOut {
  id: string;
  email: string;
  role: UserRole;
  ngo_id: string | null;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
  expires_in: number;
  user: UserOut;
}

export interface NGOOut {
  id: string;
  name: string;
  sector: string | null;
  description: string | null;
}

export interface DocumentOut {
  id: string;
  filename: string;
  content_type: string;
  created_at: string;
}

export interface DonorOut {
  id: string;
  name: string;
  sector: string | null;
  website: string | null;
  metadata: Record<string, unknown>;
}

export interface JobStatus {
  status: string;
  [key: string]: string;
}

export interface ProposalOut {
  id: string;
  donor_id: string | null;
  ngo_id: string;
  content: string;
  status: string;
  created_at: string;
}
